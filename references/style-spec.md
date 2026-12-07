# Style specification (confirmed house style, 2026-12-07)

## Canvas & timing
- 1080×1920 portrait (9:16), 30 fps, H.264/AAC MP4
- Per segment: prompt card 6.5s + image 3.6s
- End card 2.6s
- 3 segments → 32.5s total

## Prompt card stage
- Background: perspective grid floor `perspective(560px) rotateX(66deg)`, 92px cells, color rgba(150,180,220,0.32); plus radial light rays from top via `repeating-conic-gradient`. Text sits directly on grid, no grey box.
- Main title: 72px bold, blue gradient (#9fd8ff → #3a9dff → #1a6fe0), 2.5px white stroke, top 130px, centered.
- Yellow subtitle: 52px bold, #ffd447 with 1px #8a5a00 stroke, letter-spacing 0.14em, top 218px, centered. Example: "真实抓拍 · 生活质感".
- Prompt text: 31px regular, line-height 1.42, letter-spacing 0.01em, padding 30px 40px, box top 305px, width 940px, white with strong text-shadow. **Full prompt text, never condensed.** 628 chars fit without overflow.
- Fade-in: opacity 0 + y 28 + scale 0.98 + blur 10px → clear, 0.65s power3.out. Title/subtitle/grid fade in over 0.35–0.5s.
- Voiceover plays during this stage (starts 0.1s after card).

## Image stage
- Image centered: 880×1540, object-fit contain, top 225px.
- Rotation entrance: scale 0.86 + rotation -9° → scale 1 + rotation 0°, 0.7s back.out(1.2).
- **No bottom caption.** Sparkle SFX plays at the moment the image appears.
- No voiceover during this stage.

## End card
- White "你最喜欢哪一条？" 68px bold at top 830px, blue "评论区告诉我" 38px at top 950px.
- Short voiceover "你最喜欢哪一条？".

## Audio
- Voice: edge-tts `zh-CN-XiaoyiNeural` (bright young female), gain 1.4, limiter 0.90.
- Prompt voiceover pattern: "这个提示词可以帮你生成一张 XXX".
- SFX: bundled `sparkle.mp3`, volume 0.35, at each image appearance (6.5 / 10.1 / 13.7s ...).
- BGM: gentle piano/plucked-string bed (see `make_bgm.py`), volume 5.0 in amix, ~-40 to -31 dB in the mix, overall peak ~-8 dB.
- **Never use sustained sine waves for BGM** — the user called that "too electronic".
- No narration during image stage; no caption on image.

## Color/contrast notes
- Text on grid needs strong text-shadow `0 2px 12px rgba(0,0,0,0.95)` to stay readable.
- Yellow subtitle must be large and bright — the user explicitly asked for a "黄色醒目的大字".
