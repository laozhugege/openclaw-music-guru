# 🎧 Music Guru - Your Personal Radio DJ / 你的私人电台 DJ

Music Guru is a sophisticated music discovery and introduction skill for **OpenClaw**. It automatically detects what's playing on your **Spotify** or **Apple Music** (macOS) and generates a deep, professional radio DJ-style introduction.

Music Guru 是一个为 **OpenClaw** 设计的深度音乐发现与介绍技能。它能自动检测 macOS 上 **Spotify** 或 **Apple Music** 正在播放的歌曲，并生成专业的电台 DJ 风格深度介绍。

---

## ✨ Features / 核心功能

- **智能识别 (Smart Detection)**: Auto-detects tracks from Spotify & Apple Music. 自动识别当前播放曲目。
- **双语支持 (Bilingual)**: Automatic language switching based on your trigger (English/Chinese). 根据触发词（中/英文）自动切换介绍语言。
- **深度百科 (Deep Insight)**: 800-1200 words of rich content including artist bio, song meaning, and music genre analysis. 800-1200 字的深度内容，涵盖艺人生平、曲目解析、流派背景等。
- **相似推荐 (Recommendations)**: 3-4 similar artist recommendations to expand your music horizon. 3-4 位同风格艺人深度推荐。
- **幕后故事 (Behind the Scenes)**: Hidden stories and recording trivia. 挖掘录音背后的趣闻与音乐史话。

---

## 🚀 Installation / 安装

### 1. Requirements / 环境要求
- **macOS** (Required for AppleScript integration)
- **Python 3.7+**
- **Ollama** (Running locally with `minimax-m2.5:cloud` or `gemma3`)

### 2. Manual Installation / 手动安装
Clone this repository into your OpenClaw skills directory:
将此仓库克隆到你的 OpenClaw skills 目录：

```bash
git clone https://github.com/your-username/music-guru.git ~/.openclaw/skills/music-guru
```

Install dependencies / 安装依赖：
```bash
pip3 install requests
```

---

## 🛠 Usage / 使用方法

Simply trigger the skill via OpenClaw using these keywords:
在 OpenClaw 中通过以下关键词触发：

### English Intro (Full Version)
- "who is playing?"
- "music guru"
- "hey dj, who is this?"

### 中文深度介绍 (完整版)
- "正在播放什么"
- "介绍这首歌"
- "介绍当前的音乐"

---

## ⚙️ Configuration / 配置

The skill uses **Ollama** by default. Ensure your Ollama server is running:
该技能默认使用 Ollama，请确保服务已启动：

```bash
ollama serve
ollama pull minimax-m2.5:cloud
```

---

## 📝 License

MIT License. Feel free to use and contribute!

---

*Powered by OpenClaw & AI.*
