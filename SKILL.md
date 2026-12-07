---
name: prompt-showcase-video
description: Create a 9:16 vertical short video showcasing AI image prompts, where each segment shows the full prompt text on a perspective-grid card with a blue title, yellow subtitle, bright voiceover and sparkle sound, followed by the generated image rotating in. Use when the user wants to make a "prompt showcase" / "提示词展示" short video for Douyin, Xiaohongshu or similar platforms, especially when they provide prompt texts and matching images and want a finished MP4.
agent_created: true
---

# Prompt Showcase Video

## Purpose

Build a polished 9:16 vertical short video that showcases AI image prompts. Each segment follows the same rhythm: a prompt card (blue gradient title + yellow highlight subtitle + the **complete** prompt text on a perspective-grid background) with a bright Chinese voiceover, then the generated image rotating in with a sparkle sound. A short end card asks "你最喜欢哪一条？". This is a fixed house style confirmed by the user on 2026-12-07; reuse it without re-asking unless the user requests changes.

## When to use

- The user provides prompt texts + matching images and wants a showcase video.
- The user asks for a "提示词展示视频" / "prompt series" / similar short video.
- The user says "按上次那种风格" / "用之前的风格" for this kind of video.

Do not use for general video editing, explainer videos, or videos with a presenter.

## Required inputs from the user

Collect these before building (ask only for what is missing):

1. **Prompts** — one full prompt text per segment. **Never condense the prompt.** The user explicitly rejected condensed versions. Use small font (~31px) to fit 500–630 characters on one screen instead.
2. **Images** — one image per prompt, with real file paths.
3. **Per-segment labels** — a short blue title (e.g. "超写实生活抓拍") and a yellow highlight subtitle (e.g. "真实抓拍 · 生活质感"). If absent, generate them from the prompt topic.
4. **Voiceover text** — defaults to "这个提示词可以帮你生成一张 XXX" where XXX is a short description of the image; the user approves this pattern.

## Quick start

Run the build script, which handles the whole pipeline:

```bash
python3 scripts/build.py --config config.json --project /abs/path/to/project
```

`config.json` format (see `assets/config.example.json`):

```json
{
  "segments": [
    {
      "prompt": "完整提示词原文，不要精简...",
      "image": "/abs/path/to/image1.png",
      "title": "超写实生活抓拍",
      "theme": "真实抓拍 · 生活质感",
      "voice": "这个提示词可以帮你生成一张超写实的生活感手机快照。"
    }
  ],
  "end_voice": "你最喜欢哪一条？",
  "output": "/abs/path/to/renders/showcase.mp4"
}
```

The script:
1. Creates the project directory and copies images into `assets/images/`.
2. Generates the `index.html` composition from the HTML template.
3. Generates the Chinese voiceover with `edge-tts` (`zh-CN-XiaoyiNeural`, bright young female).
4. Copies the bundled `sparkle.mp3` SFX and local `gsap.min.js` (no CDN needed).
5. Generates a gentle piano-like BGM (`scripts/make_bgm.py`).
6. Renders frames with `scripts/render_frames.mjs` (playwright + local Chrome).
7. Encodes to MP4 and mixes voiceover + SFX + BGM with ffmpeg.
8. Prints the final output path.

## Detailed spec

Read `references/style-spec.md` for the exact visual and audio parameters (colors, font sizes, timing, audio levels, animation curves). Read `references/pipeline-notes.md` for the local-environment pitfalls and why the pipeline is built this way.

## Critical rules (learned the hard way)

- **Full prompt text only.** Never condense. Font 31px, line-height 1.42, padding 30/40px, box top 305px; 628 chars fit without overflow.
- **Prompt card ~6.5s**, image ~3.6s. Voiceover plays **during the prompt card**, sparkle SFX plays **at the moment the image appears**.
- **No caption on the image stage** — the user explicitly removed it.
- **BGM must be piano/plucked quality**, not sustained sine waves (the user called the sine version "too electronic"). `make_bgm.py` already does this.
- **Do not use HyperFrames' own renderer on this machine** — Chrome exits when opening the render page. Use `render_frames.mjs` instead.
- **Do not use `page.waitForFunction`** in the render script — it falsely times out here. Use `waitForTimeout(5000)` and `waitUntil:'load'`.
- **Do not use Kokoro TTS** — its model download from GitHub times out. Use `edge-tts`.

## Dependencies

- Python 3 with `numpy`, `soundfile`, `edge-tts` (`pip install numpy soundfile edge-tts`).
- `ffmpeg` / `ffprobe` on PATH.
- `playwright-core` and Google Chrome installed. The renderer auto-detects `playwright-core` from `PLAYWRIGHT_CORE`, local `node_modules`, global npm root, or WorkBuddy's bundled Node; if none work, run `npm install -g playwright-core`. Chrome is auto-detected on macOS/Linux/Windows; override with `PW_CHROME` / `PLAYWRIGHT_CORE` if needed.
- Local fonts: PingFang SC (macOS) for Chinese text.

## Customization

The user may ask to change the style (colors, timing, voice, music). Update `config.json` for timing/voice/labels, or edit `STYLE_CSS` / `generate_html()` in `scripts/build.py` for visual layout, then rerun `build.py`. All style constants are also documented in `references/style-spec.md`.
