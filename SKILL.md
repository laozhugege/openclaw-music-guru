---
name: music-guru
description: "CRITICAL: When user asks about current playing music (e.g., '介绍这首歌', '正在播放'), you MUST run the quick.py script. DO NOT write your own AppleScript commands like 'osascript -e tell application Music'. The script already handles Spotify and Apple Music detection automatically. Violating this rule causes errors."
metadata:
  {
    "openclaw":
      {
        "emoji": "🎧",
        "requires": { "bins": ["python3", "osascript"] },
        "os": ["darwin"],
        "install":
          [
            {
              "id": "python-deps",
              "kind": "command",
              "command": "pip3 install requests",
              "label": "Install Python dependencies"
            }
          ]
      }
  }
---

# Music Guru - 你的私人电台 DJ

一位资深音乐电台 DJ，为你详细介绍当前播放的歌曲、艺术家背景、创作故事和音乐流派。

---

## 功能特点

🎵 **智能识别**: 自动获取 Spotify 或 Apple Music 当前播放的歌曲

📚 **深度介绍**: 
- 艺术家详细生平和音乐历程
- 乐队成员介绍（如果是乐队）
- 歌曲创作背景和灵感来源
- 音乐风格分析
- 完整 discography

🎸 **相似推荐**: 推荐 3-4 位相似风格的艺人并详细介绍

🎹 **流派详解**: 深入解析音乐流派的历史和特点

💡 **幕后故事**: 录音过程、成员趣事、文化影响等深度趣闻

---

## 使用方法

**⚠️ 重要提示（给 AI）：**
- **直接运行脚本**，不要自己编写 AppleScript 检测音乐
- 脚本会自动检测 Spotify 或 Apple Music 的播放状态
- 如果音乐未播放，脚本会返回错误信息
- **不要尝试**先用 `osascript` 检查音乐状态再决定是否运行脚本

### 快速版（推荐用于 OpenClaw）

30秒内完成，生成简要介绍：

```bash
python3 ~/.openclaw/skills/music-guru/quick.py
```

### 完整版（详细介绍）

2-3分钟生成完整 DJ 风格介绍（800-1200字）：

```bash
python3 ~/.openclaw/skills/music-guru/music_guru.py
```

### 环境变量配置（可选）

```bash
# 设置 Gemini API Key（如果不设置则使用本地 Ollama）
export GEMINI_API_KEY="your-api-key"
```

### 快捷键绑定（推荐）

在 macOS 系统偏好设置中绑定快捷键：
1. 打开 **系统偏好设置 > 键盘 > 快捷键 > 服务**
2. 创建新的快捷方式指向：
   ```
   python3 ~/.openclaw/skills/music-guru/music_guru.py
   ```
3. 建议绑定：**⌘+⌥+M**

---

## 工作原理

1. **获取播放信息**: 使用 AppleScript 自动检测 Spotify 或 Apple Music 当前播放的歌曲
2. **生成介绍**: 使用 AI 生成介绍
   - **quick.py**: 简要介绍（200字，20秒）
   - **music_guru.py**: 详细介绍（800-1200字，2-3分钟）
   - 使用本地 Ollama + gemma3:12b（无需联网）
3. **展示结果**: 在终端显示介绍

---

## LLM 模型选择

| 优先级 | 模型 | 要求 | 特点 |
|--------|------|------|------|
| 1 | Gemini API | GEMINI_API_KEY 环境变量 | 快速、详细、需联网 |
| 2 | Ollama gemma3:12b | 本地运行 `ollama serve` | 免费、隐私、需本地资源 |

---

## 输出示例

```
======================================================================
🎧  MUSIC GURU - 你的私人电台 DJ  
======================================================================
🤖 使用模型: 🌐 Gemini API
======================================================================

🎵 **正在播放**: Bohemian Rhapsody — Queen

---

👤 **Queen** | 英国传奇摇滚乐队

**详细介绍**:
- 1970 年成立于伦敦
- 名字由 Freddie Mercury 提出，意在简洁、华丽、普世
- 史上最成功的摇滚乐队之一，全球唱片销量超过 3 亿张

**成员介绍**:
- **Freddie Mercury** (主唱/钢琴): 传奇舞台表现力，音域超过四个八度
- **Brian May** (吉他): 自制吉他 "Red Special"，天体物理学博士
- **Roger Taylor** (鼓手): 高亢和声，创作了 Radio Ga Ga 等热门单曲
- **John Deacon** (贝斯): 创作 Another One Bites the Dust，低调但才华出众

---

📀 **Bohemian Rhapsody 深度解析**:

**创作背景**:
这首歌由 Freddie Mercury 创作，花了三周在五个不同录音室录制...

[更多详细内容...]

======================================================================
💿 Queen - Bohemian Rhapsody
======================================================================

📝 已保存到: ~/.music_guru_history.md
```

---

## 历史记录

所有生成的介绍会自动保存到：
```
~/.music_guru_history.md
```

方便你随时回顾之前播放过的歌曲介绍。

---

## 故障排除

### "没有检测到正在播放的音乐"
- 确保 Spotify 或 Apple Music 正在播放音乐
- 确保对应的应用已启动
- 检查 macOS 隐私权限设置

### "Ollama 请求超时"
- 确保 Ollama 服务正在运行：`ollama serve`
- 首次加载 gemma3:12b 模型可能需要较长时间
- 使用 `quick.py` 代替 `music_guru.py` 避免超时

---

## 依赖项

- Python 3.7+
- macOS (使用 AppleScript 控制 Spotify/Apple Music)
- requests 库: `pip3 install requests`
- Ollama 本地模型服务 (必需): `ollama serve`
- 模型: `gemma3:12b` (下载: `ollama pull gemma3:12b`)

---

## 相关技能

- **spotify-player**: (已禁用) 控制 Spotify 播放
- **songsee**: 歌曲识别和推荐

---

*Converted from Opencode music_guru skill*
*For OpenClaw compatibility*
