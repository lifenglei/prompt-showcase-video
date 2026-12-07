# Pipeline notes & local pitfalls

## Why this pipeline exists

The natural approach would be HyperFrames, but on the target machine its renderer fails with `Requesting main frame too early!` and Chrome exits when opening the render page (both sandboxed and unsandboxed, software GPU). So this skill drives Chrome directly with playwright-core, captures every frame as PNG, then uses ffmpeg to encode and mix audio. The trade-off is slower render, but it is deterministic and works.

## Dependency setup

```bash
pip install numpy soundfile edge-tts
# ffmpeg / ffprobe on PATH
# playwright-core available to node (npm install -g playwright-core), Google Chrome installed
```

`render_frames.mjs` resolves playwright-core in this order: `PLAYWRIGHT_CORE` env var → bare specifier → local `node_modules` walking up from script/project/cwd → `npm root -g` → WorkBuddy bundled Node versions. Chrome is auto-detected on macOS/Linux/Windows; override with `PW_CHROME` if needed.

GSAP is vendored at `assets/js/gsap.min.js` and copied into each project, so rendering works offline with no CDN.

## Script responsibilities

- `build.py` — orchestrates everything; reads config, copies images, writes index.html, generates voices, BGM, frames, final mix.
- `make_bgm.py` — synthesizes plucked-note BGM. Uses harmonics with decaying envelopes (NOT sustained sine).
- `render_frames.mjs` — launches Chrome, seeks the GSAP timeline frame by frame, screenshots. Sets `.clip` visibility manually according to `data-start`/`data-duration` because the HyperFrames runtime that normally does this is absent.
- `mix.py` — encodes PNG sequence to silent MP4, then mixes voice files, sparkle SFX (duplicated to each image moment), and BGM.

## Known pitfalls

- **`page.waitForFunction` falsely times out** in `render_frames.mjs`. Use `page.waitForTimeout(5000)` with `waitUntil:'load'` instead. If a `goto` occasionally times out, just retry.
- **Kokoro TTS is unusable**: the model download from GitHub stalls at ~22MB and times out. Use edge-tts.
- **edge-tts voice**: `zh-CN-XiaoyiNeural` is the confirmed bright young female voice. `zh-CN-XiaoxiaoNeural` is more mature; the user preferred Xiaoyi.
- **amix averages inputs**: a BGM that sounds quiet alone needs a high gain (5.0) in the mix. Check with `ffmpeg -af volumedetect` on the final file rather than trusting source levels.
- **Font**: `local("PingFang SC")` works on macOS. On other OSes, replace with an installed Chinese font or bundle a woff2.
- **Full prompt text**: do not trim. If a future prompt is longer than ~630 chars, reduce font size slightly or extend `prompt_sec`, but keep all text.

## Verification checklist

1. Inspect a contact sheet of frames at prompt-card and image moments (e.g. 2s, 7s, 11s, 16s).
2. Confirm the longest prompt fits on one screen (measure `scrollHeight` vs viewport).
3. Confirm audio is not silent at prompt-card stages: `ffmpeg -ss T -t 2 -i out.mp4 -af volumedetect -f null -`.
4. Confirm SFX peaks at image moments.
5. Confirm overall peak < -3 dB (no clipping).
