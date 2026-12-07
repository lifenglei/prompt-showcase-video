#!/usr/bin/env python3
"""Build a prompt-showcase video from a JSON config.

Usage:
    python3 build.py --config config.json --project /abs/path/to/project

The config JSON:
{
  "segments": [
    {"prompt": "...", "image": "/abs/a.png", "title": "...", "theme": "...", "voice": "..."}
  ],
  "end_title": "你最喜欢哪一条？",
  "end_theme": "评论区告诉我",
  "end_voice": "你最喜欢哪一条？",
  "output": "/abs/path/showcase.mp4",
  "prompt_sec": 6.5,
  "image_sec": 3.6,
  "voice": "zh-CN-XiaoyiNeural"
}
"""
import argparse, asyncio, html, json, math, os, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
PROMPT_SEC_DEFAULT = 6.5
IMAGE_SEC_DEFAULT = 3.6
FPS = 30

STYLE_CSS = r"""
      @font-face { font-family: "CN"; src: local("PingFang SC"); font-weight: 400; }
      @font-face { font-family: "CN"; src: local("PingFang SC Semibold"); font-weight: 700; }
      :root { --ground: #000000; --ink: #ffffff; --font-display: "CN", sans-serif; }
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }
      #root { width: 100%; height: 100%; position: relative; background: var(--ground); font-family: var(--font-display); }
      .bg { position: absolute; inset: 0; background: var(--ground); }
      .rays { position: absolute; left: 50%; top: 60px; width: 1600px; height: 1600px; margin-left: -800px;
        background: repeating-conic-gradient(from 0deg at 50% 0%, rgba(200,220,255,0.10) 0deg 4deg, rgba(200,220,255,0) 4deg 12deg);
        mask-image: radial-gradient(ellipse at 50% 0%, #000 0%, transparent 62%);
        -webkit-mask-image: radial-gradient(ellipse at 50% 0%, #000 0%, transparent 62%); }
      .grid { position: absolute; left: -300px; top: 820px; width: 1680px; height: 1500px;
        background-image: linear-gradient(rgba(150,180,220,0.32) 2px, transparent 2px), linear-gradient(90deg, rgba(150,180,220,0.32) 2px, transparent 2px);
        background-size: 92px 92px; transform: perspective(560px) rotateX(66deg); transform-origin: center top;
        mask-image: linear-gradient(to bottom, transparent 0%, #000 22%, #000 78%, transparent 100%);
        -webkit-mask-image: linear-gradient(to bottom, transparent 0%, #000 22%, #000 78%, transparent 100%); }
      .title { position: absolute; left: 0; width: 1080px; top: 130px; text-align: center; font-size: 72px; font-weight: 700;
        letter-spacing: 0.02em; background: linear-gradient(180deg, #9fd8ff 0%, #3a9dff 55%, #1a6fe0 100%);
        -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
        -webkit-text-stroke: 2.5px #ffffff; filter: drop-shadow(0 4px 12px rgba(0,0,0,0.8)); }
      .theme { position: absolute; left: 0; width: 1080px; top: 218px; text-align: center; font-size: 52px; font-weight: 700;
        letter-spacing: 0.14em; color: #ffd447; -webkit-text-stroke: 1px #8a5a00;
        filter: drop-shadow(0 3px 10px rgba(0,0,0,0.9)); }
      .prompt-box { position: absolute; left: 70px; top: 305px; width: 940px; padding: 30px 40px;
        background: transparent; border-radius: 30px; text-shadow: 0 2px 12px rgba(0,0,0,0.95);
        color: #ffffff; font-size: 31px; font-weight: 400; line-height: 1.42; letter-spacing: 0.01em; text-align: left; }
      .photo { position: absolute; left: 100px; top: 225px; width: 880px; height: 1540px; object-fit: contain; }
      .end-line { position: absolute; left: 0; width: 1080px; top: 830px; text-align: center; color: var(--ink);
        font-size: 68px; font-weight: 700; letter-spacing: 0.02em; text-shadow: 0 3px 14px rgba(0,0,0,0.9); }
      .end-sub { position: absolute; left: 0; width: 1080px; top: 950px; text-align: center; color: #9fd8ff;
        font-size: 38px; font-weight: 400; letter-spacing: 0.08em; }
"""


def generate_html(segments, prompt_sec, image_sec, end_title, end_theme):
    total = len(segments) * (prompt_sec + image_sec) + 2.6
    parts = []
    parts.append(f'''<!doctype html>
<html lang="zh" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="assets/js/gsap.min.js"></script>
<style>{STYLE_CSS}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total:.2f}" data-width="1080" data-height="1920">
<div id="bg" class="bg clip" data-start="0" data-duration="{total:.2f}" data-track-index="0" data-layout-ignore></div>
''')
    tl = []
    for i, seg in enumerate(segments, 1):
        card = (i - 1) * (prompt_sec + image_sec)
        pic = card + prompt_sec
        voice_dur = seg.get("voice_duration", prompt_sec - 1.1)
        parts.append(f'''<div id="rays{i}" class="clip rays" data-start="{card:.2f}" data-duration="{prompt_sec}" data-track-index="0" data-layout-ignore></div>
<div id="grid{i}" class="clip grid" data-start="{card:.2f}" data-duration="{prompt_sec}" data-track-index="0" data-layout-ignore></div>
<div id="t{i}" class="clip title" data-start="{card:.2f}" data-duration="{prompt_sec}" data-track-index="1">{html.escape(seg["title"])}</div>
<div id="th{i}" class="clip theme" data-start="{card:.2f}" data-duration="{prompt_sec}" data-track-index="1">{html.escape(seg["theme"])}</div>
<div id="x{i}" class="clip prompt-box" data-start="{card:.2f}" data-duration="{prompt_sec}" data-track-index="2">{html.escape(seg["prompt"])}</div>
<img id="p{i}" class="clip photo" data-start="{pic:.2f}" data-duration="{image_sec}" data-track-index="1" src="assets/images/p{i}.png" />
''')
        tl.append(f'''tl.fromTo("#rays{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, {card:.2f});
tl.fromTo("#grid{i}", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, {card:.2f});
tl.fromTo("#t{i}", {{ opacity: 0, y: -24 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }}, {card:.2f});
tl.fromTo("#th{i}", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }}, {card+0.1:.2f});
tl.fromTo("#x{i}", {{ opacity: 0, y: 28, scale: 0.98, filter: "blur(10px)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.65, ease: "power3.out" }}, {card+0.05:.2f});
tl.fromTo("#p{i}", {{ opacity: 0, scale: 0.86, rotation: -9 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.7, ease: "back.out(1.2)" }}, {pic:.2f});
''')
    end = len(segments) * (prompt_sec + image_sec)
    parts.append(f'''<div id="endline" class="clip end-line" data-start="{end:.2f}" data-duration="2.6" data-track-index="1">{html.escape(end_title)}</div>
<div id="endsub" class="clip end-sub" data-start="{end:.2f}" data-duration="2.6" data-track-index="2">{html.escape(end_theme)}</div>
''')
    # audio elements
    for i in range(1, len(segments) + 1):
        card = (i - 1) * (prompt_sec + image_sec)
        parts.append(f'<audio id="n{i}" class="clip" data-start="{card+0.1:.2f}" data-duration="{prompt_sec-0.1:.2f}" data-track-index="3" data-volume="1.4" src="assets/voice/b{i}.mp3"></audio>\n')
    parts.append(f'<audio id="n{len(segments)+1}" class="clip" data-start="{end+0.1:.2f}" data-duration="2.4" data-track-index="3" data-volume="1.4" src="assets/voice/b{len(segments)+1}.mp3"></audio>\n')
    for i in range(1, len(segments) + 1):
        pic = (i - 1) * (prompt_sec + image_sec) + prompt_sec
        parts.append(f'<audio id="sfx{i}" class="clip" data-start="{pic:.2f}" data-duration="1.8" data-track-index="4" data-volume="0.35" src="assets/sfx/sparkle.mp3"></audio>\n')
    parts.append(f'''</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{''.join(tl)}
tl.fromTo("#endline", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, {end:.2f});
tl.fromTo("#endsub", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }}, {end:.2f});
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>''')
    return "".join(parts)


async def make_voices(segments, end_voice, voice, outdir):
    import edge_tts
    tasks = []
    for i, seg in enumerate(segments, 1):
        tasks.append(edge_tts.Communicate(seg["voice"], voice).save(str(outdir / f"b{i}.mp3")))
    tasks.append(edge_tts.Communicate(end_voice, voice).save(str(outdir / f"b{len(segments)+1}.mp3")))
    for i, t in enumerate(tasks, 1):
        for attempt in range(3):
            try:
                await t
                break
            except Exception as e:
                if attempt == 2:
                    raise
                await asyncio.sleep(1)


def run(cmd, **kw):
    print("+", " ".join(str(x) for x in cmd))
    subprocess.run([str(x) for x in cmd], check=True, **kw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--project", required=True)
    args = ap.parse_args()
    cfg = json.loads(Path(args.config).read_text())
    segments = cfg["segments"]
    if not segments:
        print("No segments in config", file=sys.stderr); sys.exit(1)
    prompt_sec = cfg.get("prompt_sec", PROMPT_SEC_DEFAULT)
    image_sec = cfg.get("image_sec", IMAGE_SEC_DEFAULT)
    voice = cfg.get("voice", "zh-CN-XiaoyiNeural")
    end_title = cfg.get("end_title", "你最喜欢哪一条？")
    end_theme = cfg.get("end_theme", "评论区告诉我")
    end_voice = cfg.get("end_voice", "你最喜欢哪一条？")
    total = len(segments) * (prompt_sec + image_sec) + 2.6

    proj = Path(args.project).resolve()
    (proj / "assets/images").mkdir(parents=True, exist_ok=True)
    (proj / "assets/voice").mkdir(parents=True, exist_ok=True)
    (proj / "assets/sfx").mkdir(parents=True, exist_ok=True)
    (proj / "assets/bgm").mkdir(parents=True, exist_ok=True)
    (proj / "assets/js").mkdir(parents=True, exist_ok=True)
    (proj / "capture/frames").mkdir(parents=True, exist_ok=True)
    (proj / "renders").mkdir(parents=True, exist_ok=True)

    # images
    for i, seg in enumerate(segments, 1):
        src = Path(seg["image"]).resolve()
        if not src.exists():
            print(f"Image not found: {src}", file=sys.stderr); sys.exit(1)
        shutil.copy2(src, proj / f"assets/images/p{i}.png")
    shutil.copy2(SKILL / "assets/sparkle.mp3", proj / "assets/sfx/sparkle.mp3")
    shutil.copy2(SKILL / "assets/js/gsap.min.js", proj / "assets/js/gsap.min.js")

    # html
    (proj / "index.html").write_text(generate_html(segments, prompt_sec, image_sec, end_title, end_theme))

    # voices
    asyncio.run(make_voices(segments, end_voice, voice, proj / "assets/voice"))

    # bgm
    run([sys.executable, SKILL / "scripts/make_bgm.py", "--duration", str(total), "--out", proj / "assets/bgm/bgm.m4a"])

    # frame render
    run(["node", SKILL / "scripts/render_frames.mjs", "--project", str(proj), "--duration", str(total)])

    # encode + mix
    run([sys.executable, SKILL / "scripts/mix.py",
         "--project", str(proj),
         "--segments", str(len(segments)),
         "--prompt-sec", str(prompt_sec),
         "--image-sec", str(image_sec),
         "--total", str(total),
         "--output", str(Path(cfg["output"]).resolve() if cfg.get("output") else proj / "renders/showcase.mp4")])
    print("DONE")


if __name__ == "__main__":
    main()
