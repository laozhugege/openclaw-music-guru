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

# 多语言支持
LANGUAGE = "zh"  # 默认中文

def detect_language(args):
    """检测触发语言"""
    en_triggers = ["music guru", "who is playing", "dj", "hey", "hi", "what", "playing", "song", "artist"]
    query = " ".join(args).lower()
    for trigger in en_triggers:
        if trigger in query:
            return "en"
    return "zh"

# LLM: Ollama + minimax-m2.5:cloud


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


def query_ollama(prompt):
    """调用 Ollama 本地模型"""
    try:
        print("🔄 正在使用本地 Ollama + minimax-m2.5:cloud...")
        response = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={
                "model": "minimax-m2.5:cloud",
                "prompt": prompt,
                "stream": False
            },
            timeout=120
        )
        if response.status_code == 200:
            return response.json().get("response", ""), "ollama"
        else:
            return None, f"Ollama HTTP {response.status_code}"
    except requests.exceptions.Timeout:
        return None, "Ollama 请求超时（模型可能需要更长时间生成）"
    except Exception as e:
        return None, f"Ollama 异常: {e}"


def generate_dj_intro(track_info):
    """生成电台 DJ 风格的详细介绍"""

    source_text = "Spotify" if track_info.get('source') == "Spotify" else "Apple Music"

    if LANGUAGE == "en":
        prompt = f"""You are a seasoned radio DJ, providing a detailed introduction to the song and artist currently playing.

Please generate a detailed and rich music introduction (about 800-1200 words) in English, with an enthusiastic, professional, and interesting radio DJ style.

**Now Playing**: {track_info['track']} - {track_info['artist']}
**Album**: {track_info['album']}
**Duration**: {format_duration(track_info['duration'])}
**Platform**: {source_text}

Please output following the detailed structure below (using Markdown format):

🎵 **Now Playing**: [Song Name] — [Artist Name]
📱 **Platform**: {source_text}

---

👤 **[Artist/Band Name]** | [One-sentence positioning]

**Detailed Introduction**:
- Year and location formed
- Meaning/origin of the name
- Status and influence in music history
- Evolution of musical style

If it is a **Band**, please introduce each member in detail:
- Vocals: Name, role, musical style characteristics
- Guitarist: Name, playing style, equipment features
- Bassist: Name, role
- Drummer: Name, rhythmic style
- Keyboard/Other: Name, contribution
- History of member changes (if any)
- **Similar Artist Recommendations**: Recommend 2-3 artists with the closest style, and summarize the similarities in one sentence

If it is a **Solo Artist**, please introduce:
- Real name, birthplace, upbringing background
- Musical enlightenment and sources of influence
- Important milestones in their career
- Well-known musicians they have collaborated with
- **Similar Artist Recommendations**: Recommend 2-3 artists with the closest style, and summarize the similarities in one sentence

---

📀 **Deep Analysis of {track_info['track']}**:

**Background of Creation**:
- Under what background was this song created
- What was the source of inspiration
- Any stories during the creation process

**Musical Analysis**:
- Musical style, arrangement characteristics
- What instruments/sound effects were used
- Song structure and emotional changes
- Lyrics theme and expression

**Review and Influence**:
- How did music critics evaluate it
- Its position in the artist's repertoire
- Impact on later generations

---

💿 **Full Discography**:

**Studio Albums** (List all, with a brief intro to style/status for each):
1. **[Album Name]** ([Year]) - [One-sentence intro to style/status]
2. ...

**EPs and Important Singles**:
- List important EPs and singles

**Live Albums** (if any):
- List and introduce

---

🎸 **In-depth Recommendations of Similar Artists** (3-4 artists):

Detailed introduction for each artist:
- **[Artist Name]**: [One-sentence positioning]
  - Why is the style similar to the current artist
  - Recommended representative works
  - Differences and connections with the current artist

---

🎹 **Music Genre Overview**:

**Main Genre**: [Genre Name]

Detailed introduction:
- History and origin of the genre
- Core characteristics and signature elements
- Representative bands/artists
- Unique contribution of the current artist to this genre

---

💡 **Deep Trivia/Behind the Scenes** (3-4 stories):

1. **Recording Process**: Legendary stories, difficulties, or interesting details during album recording
2. **Member Stories**: Interesting anecdotes, conflicts, or deep friendships between band members
3. **Industry Impact**: Influence on other musicians, stories of being covered/sampled
4. **Cultural Impact**: Use in movies/games/commercials, fan culture

---

🎤 **DJ Closing Remarks**:
Summarize in 2-3 sentences, invite listeners to continue enjoying, and preview the next episode.

The tone should be like a late-night radio DJ: enthusiastic, professional, infectious, and full of storytelling. Create a sense of atmosphere, as if the listener is in a record store or a late-night radio studio. The content must be rich and detailed; do not be brief."""
    else:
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
- **相似艺人推荐**：推荐 2-3 位风格最接近的艺人，并一句话概括相似点

如果是**独唱艺人**，请介绍：
- 本名、出生地、成长背景
- 音乐启蒙和影响来源
- 职业生涯重要节点
- 合作过的知名音乐人
- **相似艺人推荐**：推荐 2-3 位风格最接近的艺人，并一句话概括相似点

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

    return query_ollama(prompt)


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
    llm_text = "🖥️  Ollama + minimax-m2.5:cloud" if llm_source == "ollama" else "❓ Unknown"
    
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
    global LANGUAGE
    LANGUAGE = detect_language(sys.argv[1:])

    # 获取当前播放信息（自动检测平台）
    track_info = get_current_track()

    if not track_info:
        if LANGUAGE == "en":
            print("""
❌ Unable to get music playback information

Possible reasons:
1. Neither Spotify nor Apple Music is playing music
2. Both apps are not running
3. Permission issues

Please make sure Spotify or Apple Music is playing music before trying again.
""")
        else:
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
    
    if LANGUAGE == "en":
        print(f"{source_icon} Detected {source_name} is playing")
        print(f"🎵 Analyzing: {track_info['artist']} - {track_info['track']}")
        print("⏳ Generating detailed DJ-style intro, please wait...\n")
    else:
        print(f"{source_icon} 检测到 {source_name} 正在播放")
        print(f"🎵 正在分析: {track_info['artist']} - {track_info['track']}")
        print("⏳ 正在生成 DJ 风格详细介绍，请稍候...\n")

    # 生成介绍
    intro, llm_source = generate_dj_intro(track_info)

    if intro:
        display_result(intro, track_info, llm_source)
    else:
        if LANGUAGE == "en":
            print("❌ Failed to generate intro, please check:")
            print("   1. Ollama is running (ollama serve)")
            print("   2. Model is downloaded (ollama pull minimax-m2.5:cloud)")
        else:
            print("❌ 生成介绍失败，请检查：")
            print("   1. Ollama 是否正在运行 (ollama serve)")
            print("   2. 模型是否已下载 (ollama pull minimax-m2.5:cloud)")
        sys.exit(1)


if __name__ == "__main__":
    main()
