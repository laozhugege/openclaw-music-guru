#!/usr/bin/env python3
"""
Music Guru Quick - 快速版（只返回歌曲信息 + AI 指令）
"""

import subprocess
import sys

# Language support
LANGUAGE = "zh"

def detect_language(args):
    en_triggers = ["en", "english", "music guru", "who is playing", "dj", "hey", "hi", "what", "playing", "song", "artist"]
    query = " ".join(args).lower()
    for trigger in en_triggers:
        if trigger in query:
            return "en"
    return "zh"


def get_spotify_info():
    """获取 Spotify 播放信息"""
    script = '''
    tell application "Spotify"
        if it is running then
            if player state is playing then
                return (name of current track) & "|||" & (artist of current track) & "|||" & (album of current track) & "|||Spotify"
            end if
        end if
    end tell
    return "NOT_PLAYING"
    '''
    try:
        result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=3)
        if result.returncode == 0 and "|||" in result.stdout:
            parts = result.stdout.strip().split("|||")
            return {
                "track": parts[0],
                "artist": parts[1],
                "album": parts[2],
                "source": "Spotify",
                "icon": "🟢"
            }
    except Exception as e:
        print(f"Spotify error: {e}", file=sys.stderr)
    return None


def get_apple_music_info():
    """获取 Apple Music 播放信息"""
    script = '''
    tell application "Music"
        if it is running then
            if player state is playing then
                return (name of current track) & "|||" & (artist of current track) & "|||" & (album of current track) & "|||Apple Music"
            end if
        end if
    end tell
    return "NOT_PLAYING"
    '''
    try:
        result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=3)
        if result.returncode == 0 and "|||" in result.stdout:
            parts = result.stdout.strip().split("|||")
            return {
                "track": parts[0],
                "artist": parts[1],
                "album": parts[2],
                "source": "Apple Music",
                "icon": "🍎"
            }
    except Exception as e:
        print(f"Apple Music error: {e}", file=sys.stderr)
    return None


def get_current_track():
    """自动检测平台"""
    spotify = get_spotify_info()
    if spotify:
        return spotify
    apple = get_apple_music_info()
    if apple:
        return apple
    return None


def main():
    global LANGUAGE
    
    # 语言检测逻辑
    user_args = sys.argv[1:]
    args_str = " ".join(user_args).lower()
    
    show_bilingual = False
    
    # 显式参数重写
    if "en" in user_args or "english" in user_args:
        LANGUAGE = "en"
    elif "zh" in user_args or "chinese" in user_args:
        LANGUAGE = "zh"
    elif not user_args:
        # 如果完全没参数，设为双语兜底模式
        show_bilingual = True
        LANGUAGE = "zh"  # 默认为 zh 只是占位
    else:
        # 有参数但不是显式的 en/zh，进行模糊匹配
        LANGUAGE = detect_language(user_args)

    track = get_current_track()
    
    if not track:
        if LANGUAGE == "en":
            print("❌ No music playback detected")
        else:
            print("❌ 没有检测到正在播放的音乐")
        return
    
    # 1. 基础信息输出
    print(f"{track['icon']} {track['source']}")
    print(f"🎵 {track['artist']} - {track['track']}")
    print(f"💿 {track['album']}")
    print()

    # 2. 指令区块定义
    en_instr = """============================================================
⚠️  EN-TRIGGER INSTRUCTION (If user prompt is English)  ⚠️
============================================================
LANGUAGE: You MUST reply 100% IN ENGLISH. Do NOT use ANY Chinese characters.
LENGTH: You MUST output a FULL, DETAILED introduction (800-1200 words).
ROLE: You are a professional late-night radio DJ.
SECTIONS: 1. Artist Bio, 2. Song Analysis, 3. Discography, 4. Similar Artists, 5. Genre, 6. Trivia, 7. Closing.
============================================================"""

    zh_instr = """============================================================
⚠️  中-触发指令 (如果用户提示词是中文)  ⚠️
============================================================
语言：请务必扮演一位专业的电台 DJ，提供一份**非常详细的完整版**中文音乐介绍。
篇幅：约 800-1200 字。
内容：包含艺人生平、歌曲解析、完整作品集、相似推荐、流派详述、深度趣闻。
============================================================"""

    # 3. 根据检测逻辑输出指令
    if show_bilingual:
        print(en_instr)
        print()
        print(zh_instr)
    elif LANGUAGE == "en":
        print(en_instr)
    else:
        print(zh_instr)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"⚠️ 运行出错: {e}", file=sys.stderr)
        sys.exit(1)
