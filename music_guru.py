#!/usr/bin/env python3
"""
Music Guru - 你的私人电台 DJ (支持 Spotify + Apple Music)

快捷键触发后，自动介绍当前播放的音乐：
- 歌曲背景和创作故事
- 艺术家详细生平和代表作
- 同风格艺人推荐
- 音乐流派特点

支持平台: Spotify (macOS) + Apple Music / Music.app (macOS)
使用: 绑定到 macOS 快捷键 (如 ⌘+⌥+M)
"""

import os
import sys
import subprocess
import json
import requests
import time
from datetime import datetime

# 配置
OLLAMA_HOST = "http://localhost:11434"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODEL = "gemini-2.0-flash"

# LLM 优先级:
# 1. Gemini API (如果有额度)
# 2. Ollama + gemma3:12b (本地备用)


def get_spotify_info():
    """使用 AppleScript 获取当前 Spotify 播放信息"""
    script = '''
    tell application "Spotify"
        if it is running then
            if player state is playing then
                set trackName to name of current track
                set artistName to artist of current track
                set albumName to album of current track
                set trackDuration to duration of current track
                return trackName & "|||" & artistName & "|||" & albumName & "|||" & trackDuration & "|||Spotify"
            else
                return "NOT_PLAYING"
            end if
        else
            return "NOT_RUNNING"
        end if
    end tell
    '''
    
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return None
        
        output = result.stdout.strip()
        if output in ["NOT_PLAYING", "NOT_RUNNING"]:
            return None
        
        parts = output.split("|||")
        if len(parts) >= 4:
            return {
                "track": parts[0],
                "artist": parts[1],
                "album": parts[2],
                "duration": parts[3],
                "source": parts[4] if len(parts) > 4 else "Spotify",
                "source_icon": "🟢"
            }
        return None
    except Exception as e:
        print(f"❌ 获取 Spotify 信息失败: {e}")
        return None


def get_apple_music_info():
    """使用 AppleScript 获取当前 Apple Music (Music.app) 播放信息"""
    script = '''
    tell application "Music"
        if it is running then
            if player state is playing then
                set trackName to name of current track
                set artistName to artist of current track
                set albumName to album of current track
                set trackDuration to duration of current track
                return trackName & "|||" & artistName & "|||" & albumName & "|||" & trackDuration & "|||Apple Music"
            else
                return "NOT_PLAYING"
            end if
        else
            return "NOT_RUNNING"
        end if
    end tell
    '''
    
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode != 0:
            return None
        
        output = result.stdout.strip()
        if output in ["NOT_PLAYING", "NOT_RUNNING"]:
            return None
        
        parts = output.split("|||")
        if len(parts) >= 4:
            return {
                "track": parts[0],
                "artist": parts[1],
                "album": parts[2],
                "duration": parts[3],
                "source": parts[4] if len(parts) > 4 else "Apple Music",
                "source_icon": "🍎"
            }
        return None
    except Exception as e:
        print(f"❌ 获取 Apple Music 信息失败: {e}")
        return None


def get_current_track():
    """
    自动检测当前播放的音乐
    优先级: Spotify > Apple Music
    """
    # 先尝试 Spotify
    spotify_info = get_spotify_info()
    if spotify_info:
        return spotify_info
    
    # 再尝试 Apple Music
    apple_music_info = get_apple_music_info()
    if apple_music_info:
        return apple_music_info
    
    return None


def format_duration(ms):
    """将毫秒格式化为分钟:秒"""
    try:
        seconds = int(ms) / 1000
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}:{secs:02d}"
    except:
        return "?"


def query_gemini(prompt):
    """调用 Gemini API"""
    if not GEMINI_API_KEY:
        return None, "API Key 未设置"
    
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
        
        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 2000
            }
        }
        
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            if "candidates" in data and len(data["candidates"]) > 0:
                return data["candidates"][0]["content"]["parts"][0]["text"], "success"
            else:
                return None, "API 返回空结果"
        elif response.status_code == 429:
            error_data = response.json()
            if "Quota exceeded" in str(error_data):
                return None, "quota_exceeded"
            return None, f"速率限制 (429)"
        else:
            return None, f"HTTP {response.status_code}"
            
    except requests.exceptions.Timeout:
        return None, "请求超时"
    except Exception as e:
        return None, f"请求异常: {e}"


def query_ollama(prompt):
    """调用 Ollama 本地模型"""
    try:
        print("🔄 正在使用本地 Ollama + gemma3:12b...")
        response = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": "gemma3:12b",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )
        if response.status_code == 200:
            return response.json().get("response", ""), "success"
        else:
            return None, f"Ollama HTTP {response.status_code}"
    except requests.exceptions.Timeout:
        return None, "Ollama 请求超时（模型可能需要更长时间生成）"
    except Exception as e:
        return None, f"Ollama 异常: {e}"


def query_llm_with_fallback(prompt):
    """
    智能选择 LLM：
    1. 优先使用 Gemini API
    2. 如果额度用完或失败，自动回退到 Ollama
    """
    
    # 第一步：尝试 Gemini API
    if GEMINI_API_KEY:
        print("🌐 正在使用 Gemini API...")
        result, status = query_gemini(prompt)
        
        if result:
            return result, "gemini"
        
        if status == "quota_exceeded":
            print(f"⚠️ Gemini API 额度已用完，自动切换到本地模型...")
        else:
            print(f"⚠️ Gemini API 失败: {status}，尝试本地模型...")
    else:
        print("ℹ️ Gemini API Key 未设置，直接使用本地模型...")
    
    # 第二步：回退到 Ollama
    result, status = query_ollama(prompt)
    
    if result:
        return result, "ollama"
    else:
        return None, f"所有模型都失败: {status}"


def generate_dj_intro(track_info):
    """生成电台 DJ 风格的详细介绍"""

    source_text = "Spotify" if track_info.get('source') == "Spotify" else "Apple Music"

    prompt = f"""你是一位资深音乐电台 DJ，正在详细介绍当前播放的歌曲和艺人。

请用中文，以热情、专业、有趣的电台 DJ 风格，生成一篇详细、丰富的音乐介绍（篇幅约 800-1200 字）。

**当前播放**: {track_info['track']} - {track_info['artist']}
**专辑**: {track_info['album']}
**时长**: {format_duration(track_info['duration'])}
**播放平台**: {source_text}

请按以下详细结构输出（使用 Markdown 格式）：

🎵 **正在播放**: [歌曲名] — [艺人名]
📱 **平台**: {source_text}

---

👤 **[艺人/乐队名]** | [一句话定位]

**详细介绍**：
- 成立时间、地点
- 名字的含义/由来
- 在音乐史上的地位和影响
- 风格演变历程

如果是**乐队**，请详细介绍每位成员：
- 主唱：名字、角色、音乐风格特点
- 吉他手：名字、演奏风格、设备特色
- 贝斯手：名字、角色
- 鼓手：名字、节奏风格
- 键盘/其他：名字、贡献
- 成员变动历史（如果有）

如果是**独唱艺人**，请介绍：
- 本名、出生地、成长背景
- 音乐启蒙和影响来源
- 职业生涯重要节点
- 合作过的知名音乐人

---

📀 **{track_info['track']} 深度解析**：

**创作背景**：
- 这首歌是在什么背景下创作的
- 灵感来源是什么
- 创作过程有什么故事

**音乐分析**：
- 音乐风格、编曲特点
- 使用了什么乐器/音效
- 歌曲结构和情绪变化
- 歌词主题和表达

**评价和影响**：
- 乐评人如何评价
- 在艺人作品集中的地位
- 对后世的影响

---

💿 **完整 discography**：

**录音室专辑**（列出所有，每张介绍风格和代表作）：
1. **[专辑名]** ([年份]) - [一句话介绍风格/地位]
2. ...

**EP 和重要单曲**：
- 列出重要 EP 和单曲

**现场专辑**（如果有）：
- 列出并介绍

---

🎸 **相似风格艺人深度推荐**（3-4 位）：

对每位艺人详细介绍：
- **[艺人名]**：[一句话定位]
  - 为什么和当前艺人风格相似
  - 代表作品推荐
  - 与当前艺人的区别和联系

---

🎹 **音乐流派详解**：

**主要流派**：[流派名称]

详细介绍：
- 流派历史和起源
- 核心特点和标志性元素
- 代表乐队/艺人
- 当前艺人在这个流派中的独特贡献

---

💡 **深度趣闻/幕后故事**（3-4 个）：

1. **录音过程**：专辑录制时的传奇故事、困难、有趣细节
2. **成员故事**：乐队成员间的趣事、冲突或深厚友谊
3. **业界影响**：对其他音乐人的影响，被翻唱/采样的故事
4. **文化影响**：在影视/游戏/广告中的使用，乐迷文化

---

🎤 **DJ 结束语**：
用 2-3 句话总结，邀请听众继续欣赏，预告下期内容。

语气要像深夜电台 DJ，热情、专业、有感染力、有故事感。要有画面感，让听众仿佛置身于唱片店或深夜电台直播间。内容丰富详实，不要简略。"""

    return query_llm_with_fallback(prompt)


def display_result(content, track_info, llm_source):
    """显示结果（使用终端富文本或输出到文件）"""

    # 清屏
    os.system('clear' if os.name != 'nt' else 'cls')

    # 打印标题
    print("=" * 70)
    print("🎧  MUSIC GURU - 你的私人电台 DJ  ".center(70))
    print("=" * 70)

    # 显示播放平台和使用的模型
    source_icon = track_info.get('source_icon', '🎵')
    source_name = track_info.get('source', 'Unknown')
    llm_text = "🌐 Gemini API" if llm_source == "gemini" else "🖥️  Ollama + gemma3:12b" if llm_source == "ollama" else "❓ Unknown"
    
    print(f"{source_icon} 播放平台: {source_name}".center(70))
    print(f"🤖 使用模型: {llm_text}".center(70))
    print("=" * 70)
    print()

    # 打印内容
    print(content)
    print()
    print("=" * 70)
    print(f"💿 {track_info['artist']} - {track_info['track']}".center(70))
    print("=" * 70)

    # 同时保存到文件，方便回顾
    output_file = os.path.expanduser("~/.music_guru_history.md")
    with open(output_file, "a", encoding="utf-8") as f:
        f.write(f"\n\n{'='*70}\n")
        f.write(f"**{datetime.now().strftime('%Y-%m-%d %H:%M')}**\n")
        f.write(f"**{track_info['artist']} - {track_info['track']}**\n")
        f.write(f"**播放平台**: {source_name}\n")
        f.write(f"**使用模型**: {llm_text}\n\n")
        f.write(content)
        f.write(f"\n{'='*70}\n")

    print(f"\n📝 已保存到: {output_file}")


def main():
    """主函数"""

    # 获取当前播放信息（自动检测平台）
    track_info = get_current_track()

    if not track_info:
        print("""
❌ 无法获取音乐播放信息

可能原因：
1. Spotify 和 Apple Music 都没有在播放音乐
2. 两个应用都未运行
3. 权限问题

请确保 Spotify 或 Apple Music 正在播放音乐后再试。
""")
        sys.exit(1)

    source_name = track_info.get('source', 'Unknown')
    source_icon = track_info.get('source_icon', '🎵')
    
    print(f"{source_icon} 检测到 {source_name} 正在播放")
    print(f"🎵 正在分析: {track_info['artist']} - {track_info['track']}")
    print("⏳ 正在生成 DJ 风格详细介绍，请稍候...\n")

    # 生成介绍
    intro, llm_source = generate_dj_intro(track_info)

    if intro:
        display_result(intro, track_info, llm_source)
    else:
        print("❌ 生成介绍失败，请检查：")
        print("   1. 网络连接")
        print("   2. Gemini API Key 是否正确设置")
        print("   3. Ollama 是否正在运行 (ollama serve)")
        sys.exit(1)


if __name__ == "__main__":
    main()
