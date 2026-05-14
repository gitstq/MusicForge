<p align="center">
  <a href="#简体中文">简体中文</a> &nbsp;|&nbsp;
  <a href="#繁體中文">繁體中文</a> &nbsp;|&nbsp;
  <a href="#english">English</a>
</p>

---

<h1 id="简体中文" align="center">
  🎵 MusicForge
</h1>

<p align="center">
  <strong>轻量级 AI 音乐生成工作室 CLI 工具</strong><br>
  一条命令，从和弦进行到完整音乐文件 🎼➡️🎶
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8+-green" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="License">
  <img src="https://img.shields.io/badge/dependencies-zero_core-red" alt="Zero Dependencies">
</p>

---

## 🎉 项目介绍

**MusicForge** 是一款面向音乐创作者和开发者的轻量级命令行工具，让你在终端里就能完成从音乐理论计算到 MIDI 编曲、再到音频合成的全流程创作。

无论你是想快速生成一段 Lo-Fi 背景音乐、探索爵士和弦进行，还是用 AI 辅助编排灵感片段，MusicForge 都能胜任。核心功能零外部依赖，`pip install` 即可开箱即用。

### 🎯 适用场景

- 🎹 **音乐原型设计** — 快速试听不同调式、和弦进行的搭配效果
- 📚 **音乐理论学习** — 可视化音阶、和弦、节奏模式
- 🤖 **AI 辅助创作** — 接入大语言模型获取编排建议
- 🎬 **内容创作配乐** — 批量生成背景音乐素材
- 🔬 **音频技术探索** — 纯 Python 波形合成，零黑盒

---

## ✨ 核心特性

| 模块 | 能力 | 亮点 |
|:---:|:---|:---|
| 🎼 **音乐理论引擎** | 12 种音阶、12 种和弦类型、8 种和弦进行模板、6 种节奏模式 | 完整的乐理计算，支持音名/频率/MIDI 互转 |
| 🎹 **MIDI 生成** | 多轨 MIDI 文件生成（和弦、旋律、贝斯、鼓） | 纯 Python 实现，无需 `mido` 等第三方库 |
| 🔊 **音频合成** | 正弦波、方波、锯齿波、三角波 + ADSR 包络 + 鼓声合成 | 44.1kHz / 16bit PCM，直接导出 WAV |
| 🤖 **AI 后端** | 支持 OpenAI 兼容 API，AI 生成和弦进行、旋律、编排建议 | 可接入任意兼容 OpenAI 格式的模型服务 |
| 📋 **模板系统** | 10 个内置模板（Pop、Lo-Fi、Epic、Jazz、Rock 等） | 支持 JSON 格式自定义模板 |
| 📦 **批量生成** | 一键从全部或指定模板批量生成音乐 | 自动汇总生成报告 |
| 🎵 **WAV 导出** | 合成音频直接导出为标准 WAV 格式 | 无需 `ffmpeg` 等外部工具 |

---

## 🚀 快速开始

### 📥 安装

**方式一：从 PyPI 安装（推荐）**

```bash
pip install musicforge
```

**方式二：从源码安装**

```bash
git clone https://github.com/gitstq/MusicForge.git
cd MusicForge
pip install -e .
```

### ⚡ 5 秒上手

```bash
# 用默认参数生成一段 Pop 风格音乐
musicforge generate --root C --scale major --progression pop --bpm 120

# 用内置 Lo-Fi 模板生成一首 chill 曲子
musicforge generate --template lofi_chill --output ./music

# 查看所有可用资源
musicforge list scales
musicforge list progressions
musicforge list templates
```

### 🤖 AI 生成（需配置 API Key）

```bash
# 设置环境变量
export MUSICFORGE_AI_API_KEY="your-api-key-here"

# 用 AI 生成一段欢快风格的和弦进行
musicforge ai chords --root C --scale major --mood "uplifting"

# 用 AI 生成旋律
musicforge ai melody --root A --scale minor --mood "melancholic" --length 32

# 用 AI 获取编排建议
musicforge ai arrangement --genre jazz --mood "smooth" --duration 180
```

---

## 📖 详细使用指南

### 🎼 音乐生成

```bash
# 基础生成：指定调式、音阶、和弦进行、BPM
musicforge generate --root C --scale major --progression pop --bpm 120

# 使用模板生成
musicforge generate --template epic_cinematic --output ./cinematic

# 同时生成 MIDI 和 WAV
musicforge generate --root G --scale minor --progression emotional --bpm 90 --wav

# 自定义输出文件名和目录
musicforge generate --root D --scale dorian --progression jazz_ii_v_i --bpm 100 \
  --name my_jazz_track --output ./projects

# 精细控制轨道
musicforge generate --root E --scale minor --progression rock --bpm 140 \
  --no-drums    # 不生成鼓轨
musicforge generate --root F --scale major --progression pop --bpm 128 \
  --no-melody --no-bass  # 只保留和弦轨

# 控制循环次数
musicforge generate --template lofi_chill --repeats 6 --output ./long_track
```

### 📋 模板系统

MusicForge 内置 10 个精心调校的模板，覆盖主流音乐风格：

| 模板名 | 风格 | 调性 | BPM |
|:---|:---|:---|:---|
| `pop_upbeat` | 欢快流行 | C Major | 128 |
| `lofi_chill` | Lo-Fi 放松 | D Minor | 82 |
| `epic_cinematic` | 史诗电影 | D Minor | 100 |
| `jazz_smooth` | 柔滑爵士 | F Major | 95 |
| `rock_energy` | 摇滚能量 | E Minor | 140 |
| `emotional_ballad` | 抒情慢歌 | A Minor | 72 |
| `blues_classic` | 经典蓝调 | E Blues | 90 |
| `ambient_pad` | 氛围音景 | C Lydian | 60 |
| `sad_pop` | 伤感流行 | G Major | 88 |
| `electronic_dance` | 电子舞曲 | A Minor | 128 |

```bash
# 查看所有模板
musicforge list templates

# 按标签筛选模板
musicforge list templates --tag chill
musicforge list templates --tag energetic
```

### 📦 批量生成

```bash
# 从全部模板批量生成
musicforge batch --all --output ./batch_output

# 从指定模板批量生成
musicforge batch --templates pop_upbeat lofi_chill jazz_smooth --output ./my_collection
```

### 🎵 音乐理论查询

```bash
# 查看音阶信息
musicforge info --scale minor --root A
musicforge info --scale blues --root E

# 查看音符频率
musicforge info --note A --octave 4

# 查看和弦进行
musicforge info --progression pop --root C
musicforge info --progression jazz_ii_v_i --root F
```

### 🔊 音频合成参数

MusicForge 支持多种波形和包络预设：

```bash
# 查看可用波形
musicforge list waveforms

# 查看可用包络预设
musicforge list envelopes

# 查看可用节奏模式
musicforge list rhythms

# 查看可用 MIDI 乐器
musicforge list instruments
```

### 🤖 AI 后端配置

AI 功能支持任何 OpenAI 兼容的 API 端点：

```bash
# 通过环境变量配置
export MUSICFORGE_AI_API_KEY="sk-xxx"
export MUSICFORGE_AI_BASE_URL="https://api.openai.com/v1"
export MUSICFORGE_AI_MODEL="gpt-4o-mini"

# 通过命令行参数配置
musicforge ai chords --root C --scale major --mood "dreamy" \
  --api-key "sk-xxx" \
  --base-url "https://your-custom-endpoint.com/v1" \
  --model "your-model-name"
```

> 💡 **提示**：未配置 API Key 时，AI 命令会自动回退到算法生成模式，不会报错中断。

### 📁 自定义模板

你可以创建 JSON 文件来定义自己的模板：

```json
{
  "name": "My Custom Track",
  "description": "A custom music template",
  "root": "C",
  "scale": "major",
  "progression": "pop",
  "bpm": 110,
  "include_melody": true,
  "include_bass": true,
  "include_drums": true,
  "repeats": 3,
  "waveform": "triangle",
  "envelope": "piano",
  "tags": ["custom", "pop", "bright"]
}
```

将 JSON 文件放入自定义模板目录，MusicForge 会自动加载。

---

## 💡 设计思路与迭代规划

### 🏗️ 设计哲学

1. **零依赖核心** — MIDI 生成和音频合成完全用纯 Python 实现，不依赖 `mido`、`numpy`、`scipy` 等第三方库。安装即用，不会因为依赖冲突而翻车。
2. **模块化架构** — 音乐理论、MIDI 生成、音频合成、AI 后端、模板系统各自独立，可以单独使用，也可以组合调用。
3. **CLI 优先** — 所有功能都通过命令行暴露，方便集成到脚本、CI/CD 流水线和自动化工作流中。
4. **渐进式复杂度** — 简单场景一条命令搞定，复杂场景有丰富的参数可以微调。
5. **AI 可选** — AI 功能是锦上添花，不是必需品。没有 API Key 照样能生成高质量音乐。

### 🗺️ 技术架构

```
musicforge/
├── __init__.py        # 包初始化 & 版本信息
├── cli.py             # CLI 命令行界面（argparse）
├── theory.py          # 音乐理论引擎（音阶、和弦、节奏）
├── midi_gen.py        # MIDI 生成器（纯 Python 实现）
├── audio.py           # 音频合成引擎（波形 + ADSR 包络）
├── ai_backend.py      # AI 后端模块（OpenAI 兼容 API）
├── templates.py       # 模板系统（内置 + 自定义）
└── export.py          # 批量导出工具
```

### 📅 迭代规划

- [x] **v1.0.0** — 核心功能发布：音乐理论引擎、MIDI 生成、音频合成、模板系统、AI 后端、批量生成
- [ ] **v1.1.0** — 增强旋律生成算法，支持更多节奏变体
- [ ] **v1.2.0** — 添加音频效果（混响、延迟、失真）
- [ ] **v2.0.0** — 交互式 REPL 模式，实时预览
- [ ] **v2.1.0** — 插件系统，支持用户扩展波形和音色

---

## 📦 打包与部署

### 构建发布包

```bash
# 安装构建工具
pip install build

# 构建 sdist 和 wheel
python -m build

# 生成的包在 dist/ 目录下
ls dist/
# musicforge-1.0.0.tar.gz
# musicforge-1.0.0-py3-none-any.whl
```

### 发布到 PyPI

```bash
# 安装 Twine
pip install twine

# 上传到 PyPI（建议先上传 TestPyPI 验证）
twine upload dist/*
```

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir -e .

ENTRYPOINT ["musicforge"]
```

```bash
# 构建镜像
docker build -t musicforge .

# 使用
docker run --rm musicforge generate --template lofi_chill --output /music
docker run --rm -v $(pwd)/output:/music musicforge batch --all --output /music
```

---

## 🤝 贡献指南

我们欢迎各种形式的贡献！无论是修 Bug、加功能、改进文档，还是分享你用 MusicForge 创作的音乐。

### 🛠️ 开发环境搭建

```bash
git clone https://github.com/gitstq/MusicForge.git
cd MusicForge
pip install -e .

# 运行测试
python -m pytest tests/
```

### 📝 提交规范

- **Commit Message** 遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范
- **Pull Request** 请附上清晰的变更说明
- **新功能** 请先提 Issue 讨论，避免重复劳动

### 🐛 问题反馈

遇到 Bug 或有功能建议？请到 [Issues](https://github.com/gitstq/MusicForge/issues) 页面提交。

---

## 📄 开源协议

本项目基于 [MIT License](https://github.com/gitstq/MusicForge/blob/main/LICENSE) 开源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  用 ❤️ 和 🎵 打造 &nbsp;|&nbsp; Made by <a href="https://github.com/gitstq">gitstq</a>
</p>

---
---

<h1 id="繁體中文" align="center">
  🎵 MusicForge
</h1>

<p align="center">
  <strong>輕量級 AI 音樂生成工作室 CLI 工具</strong><br>
  一行指令，從和弦進行到完整音樂檔案 🎼➡️🎶
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8+-green" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="License">
  <img src="https://img.shields.io/badge/dependencies-zero_core-red" alt="Zero Dependencies">
</p>

---

## 🎉 專案介紹

**MusicForge** 是一款面向音樂創作者與開發者的輕量級命令列工具，讓你在終端裡就能完成從樂理計算到 MIDI 編曲、再到音訊合成的完整創作流程。

無論你想快速生成一段 Lo-Fi 背景音樂、探索爵士和弦進行，還是借助 AI 輔助編排靈感片段，MusicForge 都能勝任。核心功能零外部依賴，`pip install` 即可開箱即用。

### 🎯 適用場景

- 🎹 **音樂原型設計** — 快速試聽不同調式、和弦進行的搭配效果
- 📚 **樂理學習** — 視覺化音階、和弦、節奏模式
- 🤖 **AI 輔助創作** — 接入大語言模型獲取編排建議
- 🎬 **內容創作配樂** — 批次生成背景音樂素材
- 🔬 **音訊技術探索** — 純 Python 波形合成，零黑盒

---

## ✨ 核心特性

| 模組 | 能力 | 特色 |
|:---:|:---|:---|
| 🎼 **樂理引擎** | 12 種音階、12 種和弦類型、8 種和弦進行模板、6 種節奏模式 | 完整的樂理計算，支援音名/頻率/MIDI 互轉 |
| 🎹 **MIDI 生成** | 多軌 MIDI 檔案生成（和弦、旋律、貝斯、鼓） | 純 Python 實作，無需 `mido` 等第三方函式庫 |
| 🔊 **音訊合成** | 正弦波、方波、鋸齒波、三角波 + ADSR 包絡 + 鼓聲合成 | 44.1kHz / 16bit PCM，直接匯出 WAV |
| 🤖 **AI 後端** | 支援 OpenAI 相容 API，AI 生成和弦進行、旋律、編排建議 | 可接入任意相容 OpenAI 格式的模型服務 |
| 📋 **模板系統** | 10 個內建模板（Pop、Lo-Fi、Epic、Jazz、Rock 等） | 支援 JSON 格式自訂模板 |
| 📦 **批次生成** | 一鍵從全部或指定模板批次生成音樂 | 自動彙整生成報告 |
| 🎵 **WAV 匯出** | 合成音訊直接匯出為標準 WAV 格式 | 無需 `ffmpeg` 等外部工具 |

---

## 🚀 快速開始

### 📥 安裝

**方式一：從 PyPI 安裝（推薦）**

```bash
pip install musicforge
```

**方式二：從原始碼安裝**

```bash
git clone https://github.com/gitstq/MusicForge.git
cd MusicForge
pip install -e .
```

### ⚡ 5 秒上手

```bash
# 用預設參數生成一段 Pop 風格音樂
musicforge generate --root C --scale major --progression pop --bpm 120

# 用內建 Lo-Fi 模板生成一首 chill 曲子
musicforge generate --template lofi_chill --output ./music

# 查看所有可用資源
musicforge list scales
musicforge list progressions
musicforge list templates
```

### 🤖 AI 生成（需設定 API Key）

```bash
# 設定環境變數
export MUSICFORGE_AI_API_KEY="your-api-key-here"

# 用 AI 生成一段歡快風格的和弦進行
musicforge ai chords --root C --scale major --mood "uplifting"

# 用 AI 生成旋律
musicforge ai melody --root A --scale minor --mood "melancholic" --length 32

# 用 AI 獲取編排建議
musicforge ai arrangement --genre jazz --mood "smooth" --duration 180
```

---

## 📖 詳細使用指南

### 🎼 音樂生成

```bash
# 基礎生成：指定調式、音階、和弦進行、BPM
musicforge generate --root C --scale major --progression pop --bpm 120

# 使用模板生成
musicforge generate --template epic_cinematic --output ./cinematic

# 同時生成 MIDI 和 WAV
musicforge generate --root G --scale minor --progression emotional --bpm 90 --wav

# 自訂輸出檔名和目錄
musicforge generate --root D --scale dorian --progression jazz_ii_v_i --bpm 100 \
  --name my_jazz_track --output ./projects

# 精細控制軌道
musicforge generate --root E --scale minor --progression rock --bpm 140 \
  --no-drums    # 不生成鼓軌
musicforge generate --root F --scale major --progression pop --bpm 128 \
  --no-melody --no-bass  # 只保留和弦軌

# 控制循環次數
musicforge generate --template lofi_chill --repeats 6 --output ./long_track
```

### 📋 模板系統

MusicForge 內建 10 個精心調校的模板，涵蓋主流音樂風格：

| 模板名 | 風格 | 調性 | BPM |
|:---|:---|:---|:---|
| `pop_upbeat` | 歡快流行 | C Major | 128 |
| `lofi_chill` | Lo-Fi 放鬆 | D Minor | 82 |
| `epic_cinematic` | 史詩電影 | D Minor | 100 |
| `jazz_smooth` | 柔滑爵士 | F Major | 95 |
| `rock_energy` | 搖滾能量 | E Minor | 140 |
| `emotional_ballad` | 抒情慢歌 | A Minor | 72 |
| `blues_classic` | 經典藍調 | E Blues | 90 |
| `ambient_pad` | 氛圍音景 | C Lydian | 60 |
| `sad_pop` | 傷感流行 | G Major | 88 |
| `electronic_dance` | 電子舞曲 | A Minor | 128 |

```bash
# 查看所有模板
musicforge list templates

# 依標籤篩選模板
musicforge list templates --tag chill
musicforge list templates --tag energetic
```

### 📦 批次生成

```bash
# 從全部模板批次生成
musicforge batch --all --output ./batch_output

# 從指定模板批次生成
musicforge batch --templates pop_upbeat lofi_chill jazz_smooth --output ./my_collection
```

### 🎵 樂理查詢

```bash
# 查看音階資訊
musicforge info --scale minor --root A
musicforge info --scale blues --root E

# 查看音符頻率
musicforge info --note A --octave 4

# 查看和弦進行
musicforge info --progression pop --root C
musicforge info --progression jazz_ii_v_i --root F
```

### 🔊 音訊合成參數

MusicForge 支援多種波形和包絡預設：

```bash
# 查看可用波形
musicforge list waveforms

# 查看可用包絡預設
musicforge list envelopes

# 查看可用節奏模式
musicforge list rhythms

# 查看可用 MIDI 樂器
musicforge list instruments
```

### 🤖 AI 後端設定

AI 功能支援任何 OpenAI 相容的 API 端點：

```bash
# 透過環境變數設定
export MUSICFORGE_AI_API_KEY="sk-xxx"
export MUSICFORGE_AI_BASE_URL="https://api.openai.com/v1"
export MUSICFORGE_AI_MODEL="gpt-4o-mini"

# 透過命令列參數設定
musicforge ai chords --root C --scale major --mood "dreamy" \
  --api-key "sk-xxx" \
  --base-url "https://your-custom-endpoint.com/v1" \
  --model "your-model-name"
```

> 💡 **提示**：未設定 API Key 時，AI 指令會自動回退到演算法生成模式，不會報錯中斷。

### 📁 自訂模板

你可以建立 JSON 檔案來定義自己的模板：

```json
{
  "name": "My Custom Track",
  "description": "A custom music template",
  "root": "C",
  "scale": "major",
  "progression": "pop",
  "bpm": 110,
  "include_melody": true,
  "include_bass": true,
  "include_drums": true,
  "repeats": 3,
  "waveform": "triangle",
  "envelope": "piano",
  "tags": ["custom", "pop", "bright"]
}
```

將 JSON 檔案放入自訂模板目錄，MusicForge 會自動載入。

---

## 💡 設計思路與迭代規劃

### 🏗️ 設計哲學

1. **零依賴核心** — MIDI 生成和音訊合成完全用純 Python 實作，不依賴 `mido`、`numpy`、`scipy` 等第三方函式庫。安裝即用，不會因為依賴衝突而翻車。
2. **模組化架構** — 樂理引擎、MIDI 生成、音訊合成、AI 後端、模板系統各自獨立，可以單獨使用，也可以組合呼叫。
3. **CLI 優先** — 所有功能都透過命令列暴露，方便整合到腳本、CI/CD 流水線和自動化工作流中。
4. **漸進式複雜度** — 簡單場景一行指令搞定，複雜場景有豐富的參數可以微調。
5. **AI 可選** — AI 功能是錦上添花，不是必需品。沒有 API Key 照樣能生成高品質音樂。

### 🗺️ 技術架構

```
musicforge/
├── __init__.py        # 套件初始化 & 版本資訊
├── cli.py             # CLI 命令列介面（argparse）
├── theory.py          # 樂理引擎（音階、和弦、節奏）
├── midi_gen.py        # MIDI 生成器（純 Python 實作）
├── audio.py           # 音訊合成引擎（波形 + ADSR 包絡）
├── ai_backend.py      # AI 後端模組（OpenAI 相容 API）
├── templates.py       # 模板系統（內建 + 自訂）
└── export.py          # 批次匯出工具
```

### 📅 迭代規劃

- [x] **v1.0.0** — 核心功能發佈：樂理引擎、MIDI 生成、音訊合成、模板系統、AI 後端、批次生成
- [ ] **v1.1.0** — 強化旋律生成演算法，支援更多節奏變體
- [ ] **v1.2.0** — 新增音訊效果（殘響、延遲、失真）
- [ ] **v2.0.0** — 互動式 REPL 模式，即時預覽
- [ ] **v2.1.0** — 外掛系統，支援使用者擴展波形和音色

---

## 📦 打包與部署

### 建構發佈包

```bash
# 安裝建構工具
pip install build

# 建構 sdist 和 wheel
python -m build

# 生成的套件在 dist/ 目錄下
ls dist/
# musicforge-1.0.0.tar.gz
# musicforge-1.0.0-py3-none-any.whl
```

### 發佈到 PyPI

```bash
# 安裝 Twine
pip install twine

# 上傳到 PyPI（建議先上傳 TestPyPI 驗證）
twine upload dist/*
```

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir -e .

ENTRYPOINT ["musicforge"]
```

```bash
# 建構映像檔
docker build -t musicforge .

# 使用
docker run --rm musicforge generate --template lofi_chill --output /music
docker run --rm -v $(pwd)/output:/music musicforge batch --all --output /music
```

---

## 🤝 貢獻指南

我們歡迎各種形式的貢獻！無論是修 Bug、加功能、改善文件，還是分享你用 MusicForge 創作的音樂。

### 🛠️ 開發環境搭建

```bash
git clone https://github.com/gitstq/MusicForge.git
cd MusicForge
pip install -e .

# 執行測試
python -m pytest tests/
```

### 📝 提交規範

- **Commit Message** 遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範
- **Pull Request** 請附上清楚的變更說明
- **新功能** 請先提 Issue 討論，避免重複勞動

### 🐛 問題回報

遇到 Bug 或有功能建議？請到 [Issues](https://github.com/gitstq/MusicForge/issues) 頁面提交。

---

## 📄 開源協議

本專案基於 [MIT License](https://github.com/gitstq/MusicForge/blob/main/LICENSE) 開源。

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  用 ❤️ 和 🎵 打造 &nbsp;|&nbsp; Made by <a href="https://github.com/gitstq">gitstq</a>
</p>

---
---

<h1 id="english" align="center">
  🎵 MusicForge
</h1>

<p align="center">
  <strong>Lightweight AI Music Generation Studio CLI</strong><br>
  One command: from chord progressions to full music files 🎼➡️🎶
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-v1.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/python-3.8+-green" alt="Python">
  <img src="https://img.shields.io/badge/license-MIT-orange" alt="License">
  <img src="https://img.shields.io/badge/dependencies-zero_core-red" alt="Zero Dependencies">
</p>

---

## 🎉 Introduction

**MusicForge** is a lightweight command-line tool designed for music creators and developers. It lets you go from music theory calculations to MIDI composition and audio synthesis — all from your terminal.

Whether you want to quickly generate a Lo-Fi backing track, explore jazz chord progressions, or use AI to spark arrangement ideas, MusicForge has you covered. The core functionality has **zero external dependencies** — just `pip install` and you're ready to go.

### 🎯 Use Cases

- 🎹 **Music Prototyping** — Rapidly audition different keys, scales, and chord progressions
- 📚 **Music Theory Study** — Visualize scales, chords, and rhythm patterns
- 🤖 **AI-Assisted Creation** — Connect to LLMs for arrangement suggestions and ideas
- 🎬 **Content Creation** — Batch-generate background music for videos and podcasts
- 🔬 **Audio Engineering Exploration** — Pure Python waveform synthesis, no black boxes

---

## ✨ Core Features

| Module | Capabilities | Highlights |
|:---:|:---|:---|
| 🎼 **Music Theory Engine** | 12 scales, 12 chord types, 8 chord progression templates, 6 rhythm patterns | Full music theory computation with note/frequency/MIDI conversion |
| 🎹 **MIDI Generation** | Multi-track MIDI file generation (chords, melody, bass, drums) | Pure Python implementation — no `mido` or third-party libraries needed |
| 🔊 **Audio Synthesis** | Sine, square, sawtooth, triangle waves + ADSR envelopes + drum synthesis | 44.1kHz / 16-bit PCM, direct WAV export |
| 🤖 **AI Backend** | OpenAI-compatible API support for AI-generated chords, melodies, and arrangements | Works with any OpenAI-format model endpoint |
| 📋 **Template System** | 10 built-in templates (Pop, Lo-Fi, Epic, Jazz, Rock, and more) | Custom templates via JSON files |
| 📦 **Batch Generation** | One-command batch generation from all or selected templates | Auto-generated summary report |
| 🎵 **WAV Export** | Synthesized audio exported directly to standard WAV format | No `ffmpeg` or external tools required |

---

## 🚀 Quick Start

### 📥 Installation

**Option 1: Install from PyPI (Recommended)**

```bash
pip install musicforge
```

**Option 2: Install from Source**

```bash
git clone https://github.com/gitstq/MusicForge.git
cd MusicForge
pip install -e .
```

### ⚡ Up and Running in 5 Seconds

```bash
# Generate a Pop-style track with default parameters
musicforge generate --root C --scale major --progression pop --bpm 120

# Generate a chill track using the built-in Lo-Fi template
musicforge generate --template lofi_chill --output ./music

# Browse all available resources
musicforge list scales
musicforge list progressions
musicforge list templates
```

### 🤖 AI Generation (Requires API Key)

```bash
# Set environment variables
export MUSICFORGE_AI_API_KEY="your-api-key-here"

# Generate an uplifting chord progression with AI
musicforge ai chords --root C --scale major --mood "uplifting"

# Generate a melody with AI
musicforge ai melody --root A --scale minor --mood "melancholic" --length 32

# Get arrangement suggestions from AI
musicforge ai arrangement --genre jazz --mood "smooth" --duration 180
```

---

## 📖 Detailed Usage Guide

### 🎼 Music Generation

```bash
# Basic generation: specify key, scale, progression, and BPM
musicforge generate --root C --scale major --progression pop --bpm 120

# Generate using a template
musicforge generate --template epic_cinematic --output ./cinematic

# Generate both MIDI and WAV
musicforge generate --root G --scale minor --progression emotional --bpm 90 --wav

# Custom output filename and directory
musicforge generate --root D --scale dorian --progression jazz_ii_v_i --bpm 100 \
  --name my_jazz_track --output ./projects

# Fine-grained track control
musicforge generate --root E --scale minor --progression rock --bpm 140 \
  --no-drums    # Exclude drum track
musicforge generate --root F --scale major --progression pop --bpm 128 \
  --no-melody --no-bass  # Chord track only

# Control loop count
musicforge generate --template lofi_chill --repeats 6 --output ./long_track
```

### 📋 Template System

MusicForge ships with 10 carefully tuned templates covering popular music styles:

| Template | Style | Key | BPM |
|:---|:---|:---|:---|
| `pop_upbeat` | Upbeat Pop | C Major | 128 |
| `lofi_chill` | Lo-Fi Chill | D Minor | 82 |
| `epic_cinematic` | Epic Cinematic | D Minor | 100 |
| `jazz_smooth` | Smooth Jazz | F Major | 95 |
| `rock_energy` | Rock Energy | E Minor | 140 |
| `emotional_ballad` | Emotional Ballad | A Minor | 72 |
| `blues_classic` | Classic Blues | E Blues | 90 |
| `ambient_pad` | Ambient Pad | C Lydian | 60 |
| `sad_pop` | Sad Pop | G Major | 88 |
| `electronic_dance` | Electronic Dance | A Minor | 128 |

```bash
# List all templates
musicforge list templates

# Filter templates by tag
musicforge list templates --tag chill
musicforge list templates --tag energetic
```

### 📦 Batch Generation

```bash
# Batch generate from all templates
musicforge batch --all --output ./batch_output

# Batch generate from specific templates
musicforge batch --templates pop_upbeat lofi_chill jazz_smooth --output ./my_collection
```

### 🎵 Music Theory Lookup

```bash
# View scale information
musicforge info --scale minor --root A
musicforge info --scale blues --root E

# Look up note frequency
musicforge info --note A --octave 4

# View chord progressions
musicforge info --progression pop --root C
musicforge info --progression jazz_ii_v_i --root F
```

### 🔊 Audio Synthesis Parameters

MusicForge supports multiple waveforms and envelope presets:

```bash
# List available waveforms
musicforge list waveforms

# List available envelope presets
musicforge list envelopes

# List available rhythm patterns
musicforge list rhythms

# List available MIDI instruments
musicforge list instruments
```

### 🤖 AI Backend Configuration

The AI features work with any OpenAI-compatible API endpoint:

```bash
# Configure via environment variables
export MUSICFORGE_AI_API_KEY="sk-xxx"
export MUSICFORGE_AI_BASE_URL="https://api.openai.com/v1"
export MUSICFORGE_AI_MODEL="gpt-4o-mini"

# Configure via command-line arguments
musicforge ai chords --root C --scale major --mood "dreamy" \
  --api-key "sk-xxx" \
  --base-url "https://your-custom-endpoint.com/v1" \
  --model "your-model-name"
```

> 💡 **Tip**: When no API key is configured, AI commands automatically fall back to algorithmic generation mode — no errors, no interruptions.

### 📁 Custom Templates

Create a JSON file to define your own templates:

```json
{
  "name": "My Custom Track",
  "description": "A custom music template",
  "root": "C",
  "scale": "major",
  "progression": "pop",
  "bpm": 110,
  "include_melody": true,
  "include_bass": true,
  "include_drums": true,
  "repeats": 3,
  "waveform": "triangle",
  "envelope": "piano",
  "tags": ["custom", "pop", "bright"]
}
```

Drop the JSON file into the custom template directory and MusicForge will pick it up automatically.

---

## 💡 Design Philosophy & Roadmap

### 🏗️ Design Principles

1. **Zero-Dependency Core** — MIDI generation and audio synthesis are implemented in pure Python. No `mido`, `numpy`, or `scipy` required. Install and run — no dependency hell.
2. **Modular Architecture** — Music theory, MIDI generation, audio synthesis, AI backend, and template system are fully decoupled. Use them independently or compose them together.
3. **CLI-First** — Every feature is exposed via the command line, making it easy to integrate into scripts, CI/CD pipelines, and automation workflows.
4. **Progressive Complexity** — Simple use cases require a single command. Complex scenarios offer deep parameter control.
5. **AI is Optional** — AI features enhance the experience but are never required. Generate high-quality music without any API key.

### 🗺️ Architecture

```
musicforge/
├── __init__.py        # Package init & version info
├── cli.py             # CLI interface (argparse)
├── theory.py          # Music theory engine (scales, chords, rhythms)
├── midi_gen.py        # MIDI generator (pure Python implementation)
├── audio.py           # Audio synthesis engine (waveforms + ADSR envelopes)
├── ai_backend.py      # AI backend module (OpenAI-compatible API)
├── templates.py       # Template system (built-in + custom)
└── export.py          # Batch export utilities
```

### 📅 Roadmap

- [x] **v1.0.0** — Core release: music theory engine, MIDI generation, audio synthesis, template system, AI backend, batch generation
- [ ] **v1.1.0** — Enhanced melody generation algorithms, more rhythm variations
- [ ] **v1.2.0** — Audio effects (reverb, delay, distortion)
- [ ] **v2.0.0** — Interactive REPL mode with real-time preview
- [ ] **v2.1.0** — Plugin system for custom waveforms and timbres

---

## 📦 Packaging & Deployment

### Building Release Packages

```bash
# Install build tools
pip install build

# Build sdist and wheel
python -m build

# Packages are in the dist/ directory
ls dist/
# musicforge-1.0.0.tar.gz
# musicforge-1.0.0-py3-none-any.whl
```

### Publishing to PyPI

```bash
# Install Twine
pip install twine

# Upload to PyPI (test with TestPyPI first)
twine upload dist/*
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir -e .

ENTRYPOINT ["musicforge"]
```

```bash
# Build the image
docker build -t musicforge .

# Run
docker run --rm musicforge generate --template lofi_chill --output /music
docker run --rm -v $(pwd)/output:/music musicforge batch --all --output /music
```

---

## 🤝 Contributing

We welcome contributions of all kinds! Whether it's fixing bugs, adding features, improving documentation, or sharing music you've created with MusicForge.

### 🛠️ Setting Up the Dev Environment

```bash
git clone https://github.com/gitstq/MusicForge.git
cd MusicForge
pip install -e .

# Run tests
python -m pytest tests/
```

### 📝 Commit Guidelines

- Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification for commit messages
- Include a clear description of changes in your Pull Requests
- Open an Issue before starting work on new features to avoid duplicated effort

### 🐛 Bug Reports

Found a bug or have a feature request? Please file it on the [Issues](https://github.com/gitstq/MusicForge/issues) page.

---

## 📄 License

This project is released under the [MIT License](https://github.com/gitstq/MusicForge/blob/main/LICENSE).

```
MIT License

Copyright (c) 2024 gitstq

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.
```

---

<p align="center">
  Built with ❤️ and 🎵 &nbsp;|&nbsp; Made by <a href="https://github.com/gitstq">gitstq</a>
</p>
