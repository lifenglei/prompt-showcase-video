# prompt-showcase-video

一个 [WorkBuddy](https://www.workbuddy.cn/) Skill：把「提示词 + 配图」批量做成 9:16 竖屏短视频。

每段视频先展示**完整提示词原文**（蓝色渐变标题 + 黄色醒目副标题 + 透视网格背景），配明亮女声旁白；随后图片带旋转动画进入，并配清脆音效。全程有轻柔钢琴/拨弦背景音乐，片尾提问「你最喜欢哪一条？」。

这是经过多轮迭代确认的固定风格，适合抖音、小红书、视频号等平台的「提示词展示」类内容。

## 效果规格

- 1080×1920 竖屏，30fps，H.264/AAC MP4
- 每段：提示词卡 6.5 秒 + 图片 3.6 秒；默认 3 段，总长约 32.5 秒
- 旁白：`edge-tts` / `zh-CN-XiaoyiNeural`（明亮年轻女声）
- 音效：图片出现瞬间播放 `sparkle.mp3`
- BGM：合成钢琴/拨弦轻音乐（不是持续正弦波，避免电音感）
- 图片入场：`scale 0.86 + rotation -9° → scale 1 + rotation 0`

## 安装

### 方式一：在 WorkBuddy 里一句话安装（推荐）

把下面这句话发给 WorkBuddy：

```text
安装这个 skill：https://github.com/lifenglei/prompt-showcase-video
```

WorkBuddy 会读取仓库根目录的 `SKILL.md` 并注册这个技能。装完不用重启，直接说「帮我做一个提示词展示视频」即可。

### 方式二：命令行一行安装

macOS / Linux：

```bash
curl -fsSL https://raw.githubusercontent.com/lifenglei/prompt-showcase-video/main/install.sh | bash
```

或者手动克隆：

```bash
git clone https://github.com/lifenglei/prompt-showcase-video.git \
  ~/.workbuddy-ai/skills/prompt-showcase-video
```

Windows PowerShell：

```powershell
git clone https://github.com/lifenglei/prompt-showcase-video.git `
  "$env:USERPROFILE\.workbuddy-ai\skills\prompt-showcase-video"
```

## 依赖

```bash
pip install numpy soundfile edge-tts
# ffmpeg / ffprobe 需要在 PATH 中
npm install -g playwright-core
# Google Chrome 需要已安装；非默认路径用 PW_CHROME 指定
```

中文字体使用 macOS 的 PingFang SC。其他系统请把 `scripts/build.py` 里的 `STYLE_CSS` 字体换成系统已安装的中文字体。

GSAP 已内置在 `assets/js/gsap.min.js`，渲染不需要联网。

## 使用

安装后，在 WorkBuddy 里直接说：

> 用 prompt-showcase-video 这个 skill，帮我做一个提示词展示视频。提示词和图片在下面……

并提供：

1. 每段**完整提示词原文**（不要精简）
2. 每段对应的一张图片路径
3. 每段短标题、黄色副标题、旁白文案（可让 WorkBuddy 自动生成）

也可以手动调用：

```bash
python3 scripts/build.py --config config.json --project /abs/path/to/project
```

配置格式见 [`assets/config.example.json`](assets/config.example.json)。关键字段：

| 字段 | 说明 |
| --- | --- |
| `segments[].prompt` | 完整提示词原文，**禁止精简** |
| `segments[].image` | 图片绝对路径，一段一张 |
| `segments[].title` | 蓝色主标题，如「超写实生活抓拍」 |
| `segments[].theme` | 黄色副标题，如「真实抓拍 · 生活质感」 |
| `segments[].voice` | 旁白，如「这个提示词可以帮你生成一张……」 |
| `prompt_sec` / `image_sec` | 默认 6.5 / 3.6 秒 |
| `voice` | 默认 `zh-CN-XiaoyiNeural` |
| `output` | 输出 MP4 绝对路径，留空则写到项目的 `renders/showcase.mp4` |

## 目录结构

```text
SKILL.md                     # 技能说明（WorkBuddy 读取入口）
scripts/build.py             # 总编排：配置 → 页面 → 配音 → BGM → 截帧 → 混音
scripts/make_bgm.py          # 合成拨弦/钢琴质感 BGM
scripts/render_frames.mjs    # Chrome + playwright-core 逐帧截图
scripts/mix.py               # ffmpeg 编码与音频混合
assets/config.example.json   # 配置示例
assets/js/gsap.min.js        # 内置 GSAP，离线可用
assets/sparkle.mp3           # 图片出现时的音效
references/style-spec.md     # 视觉与音频参数
references/pipeline-notes.md # 本机环境坑与排查记录
```

## 常见问题

- **渲染报错 `Cannot load playwright-core`**：执行 `npm install -g playwright-core`，或设置 `PLAYWRIGHT_CORE=/path/to/playwright-core/index.mjs`。
- **找不到 Chrome**：设置 `PW_CHROME=/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`。
- **提示词溢出屏幕**：不要删减原文；可把 `prompt_sec` 调大或把 `scripts/build.py` 中 `.prompt-box` 字号从 31px 略微调小。
- **BGM 像电音**：请保持 `make_bgm.py` 的泛音衰减算法，不要换成持续正弦波和弦。

## License

MIT
