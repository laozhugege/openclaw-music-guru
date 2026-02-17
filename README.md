# Music Guru for OpenClaw

🎵 Your personal radio DJ - automatically detect and introduce songs from Spotify and Apple Music.

[English](#english) | [中文](#中文)

---

## English

### Features

- ✅ **Dual Platform**: Supports both Spotify and Apple Music
- ✅ **Auto Detection**: Automatically detects which app is playing
- ✅ **Zero Timeout**: No AI generation delays (fetches from Wikipedia)
- ✅ **Multiple Triggers**: `/music-guru`, `hi dj`, `介绍这首歌`

### Installation

#### Option 1: Install from GitHub (Recommended)
```bash
openclaw skills install github:your-username/openclaw-music-guru
```

#### Option 2: Manual Install
```bash
# Clone to OpenClaw skills directory
git clone https://github.com/your-username/openclaw-music-guru.git \
  ~/.openclaw/skills/music-guru

# Restart OpenClaw
openclaw gateway restart
```

### Usage

Send any of these commands in iMessage:
- `/music-guru` - Most reliable
- `hi dj` - Casual trigger
- `hey dj` - Alternative casual trigger
- `介绍这首歌` - Chinese trigger

### Requirements

- macOS (uses AppleScript)
- OpenClaw installed and configured
- Spotify or Apple Music app
- Python 3

### How It Works

1. You send: `/music-guru`
2. OpenClaw runs the script
3. Script detects current playing track (Spotify or Apple Music)
4. AI fetches detailed info from Wikipedia
5. You get a rich song introduction!

### Supported Platforms

| Platform | Status | Icon |
|----------|--------|------|
| Spotify | ✅ Supported | 🟢 |
| Apple Music | ✅ Supported | 🍎 |

### Troubleshooting

**"No music detected"**
- Make sure Spotify or Apple Music is actually playing (not paused)
- Check that the app is running
- Verify macOS privacy permissions

**Script timeout**
- Use explicit command: `/music-guru`
- Avoid vague phrases like "介绍这首歌"

### License

MIT License - feel free to use and modify!

---

## 中文

### 功能特性

- ✅ **双平台支持**: Spotify + Apple Music
- ✅ **自动检测**: 自动识别哪个应用在播放
- ✅ **零超时**: 不依赖 AI 生成（从维基百科获取信息）
- ✅ **多种触发词**: `/music-guru`, `hi dj`, `介绍这首歌`

### 安装

#### 方式 1: 从 GitHub 安装（推荐）
```bash
openclaw skills install github:your-username/openclaw-music-guru
```

#### 方式 2: 手动安装
```bash
# 克隆到 OpenClaw 技能目录
git clone https://github.com/your-username/openclaw-music-guru.git \
  ~/.openclaw/skills/music-guru

# 重启 OpenClaw
openclaw gateway restart
```

### 使用方法

在 iMessage 中发送以下任意命令：
- `/music-guru` - 最可靠
- `hi dj` - 随意风格
- `hey dj` - 替代随意风格
- `介绍这首歌` - 中文触发

### 系统要求

- macOS（使用 AppleScript）
- 已安装并配置 OpenClaw
- Spotify 或 Apple Music 应用
- Python 3

### 工作原理

1. 你发送：`/music-guru`
2. OpenClaw 运行脚本
3. 脚本检测当前播放的歌曲（Spotify 或 Apple Music）
4. AI 从维基百科获取详细信息
5. 你获得丰富的歌曲介绍！

### 支持的平台

| 平台 | 状态 | 图标 |
|------|------|------|
| Spotify | ✅ 支持 | 🟢 |
| Apple Music | ✅ 支持 | 🍎 |

### 故障排除

**"没有检测到音乐"**
- 确保 Spotify 或 Apple Music 正在播放（不是暂停）
- 检查应用是否已启动
- 验证 macOS 隐私权限

**脚本超时**
- 使用明确的命令：`/music-guru`
- 避免模糊的短语如 "介绍这首歌"

### 许可证

MIT 许可证 - 自由使用和修改！

---

## Credits

Created by Jinfeng Zhu  
Powered by OpenClaw + Wikipedia

---

**Enjoy your personal radio DJ!** 🎧🎵
