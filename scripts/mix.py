#!/usr/bin/env python3
"""Encode frames to MP4 and mix voiceover + sparkle SFX + BGM."""
import argparse, subprocess, sys
from pathlib import Path


def run(cmd):
    print("+", " ".join(str(x) for x in cmd))
    subprocess.run([str(x) for x in cmd], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--segments", type=int, required=True)
    ap.add_argument("--prompt-sec", type=float, required=True)
    ap.add_argument("--image-sec", type=float, required=True)
    ap.add_argument("--total", type=float, required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    proj = Path(args.project).resolve()
    silent = proj / "capturesilent.mp4"
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    run(["ffmpeg", "-y", "-v", "error", "-framerate", "30",
         "-i", str(proj / "capture/frames/f%04d.png"),
         "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", str(silent)])

    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(silent)]
    for i in range(1, args.segments + 2):
        cmd += ["-i", str(proj / f"assets/voice/b{i}.mp3")]
    cmd += ["-i", str(proj / "assets/sfx/sparkle.mp3")]
    cmd += ["-i", str(proj / "assets/bgm/bgm.m4a")]

    filters = []
    labels = []
    cycle = args.prompt_sec + args.image_sec
    for i in range(1, args.segments + 1):
        start = int(((i - 1) * cycle + 0.1) * 1000)
        filters.append(f"[{i}:a]volume=1.4,adelay={start}|{start}[a{i}]")
        labels.append(f"[a{i}]")
    end_start = int((args.segments * cycle + 0.1) * 1000)
    vi = args.segments + 1
    filters.append(f"[{vi}:a]volume=1.4,adelay={end_start}|{end_start}[a{vi}]")
    labels.append(f"[a{vi}]")

    sfx_in = args.segments + 2
    bg_in = args.segments + 3
    split_count = args.segments
    split_labels = "".join(f"[s{j}]" for j in range(1, split_count + 1))
    filters.append(f"[{sfx_in}:a]volume=0.35,asplit={split_count}{split_labels}")
    for i in range(1, args.segments + 1):
        start = int(((i - 1) * cycle + args.prompt_sec) * 1000)
        filters.append(f"[s{i}]adelay={start}|{start}[sfx{i}]")
        labels.append(f"[sfx{i}]")
    filters.append(f"[{bg_in}:a]volume=5.0[bg]")
    labels.append("[bg]")

    filters.append("".join(labels) +
                   f"amix=inputs={len(labels)}:duration=longest:dropout_transition=0,"
                   "alimiter=limit=0.90[aout]")
    cmd += ["-filter_complex", ";".join(filters),
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-t", str(args.total), str(output)]
    run(cmd)
    print("OUTPUT", output)


if __name__ == "__main__":
    main()
