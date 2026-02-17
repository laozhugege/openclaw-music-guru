#!/usr/bin/env python3
"""
Music Guru Quick - 快速版（只返回歌曲信息，不生成AI介绍）
AI会从维基百科或其他来源获取信息
"""

import subprocess
import sys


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
    track = get_current_track()
    
    if not track:
        print("❌ 没有检测到正在播放的音乐")
        print("请确保 Spotify 或 Apple Music 正在播放")
        return
    
    # 只输出检测到的歌曲信息，不生成AI介绍
    # AI会从维基百科等来源获取详细信息
    print(f"{track['icon']} {track['source']}")
    print(f"🎵 {track['artist']} - {track['track']}")
    print(f"💿 {track['album']}")
    print()
    print("请从维基百科或其他可靠来源获取这首歌曲的详细介绍。")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"⚠️ 运行出错: {e}", file=sys.stderr)
        sys.exit(1)
