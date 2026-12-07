#!/usr/bin/env python3
"""Generate a gentle piano/plucked-string style BGM (NOT electronic sine waves)."""
import argparse, subprocess, sys, wave
from pathlib import Path
import numpy as np

SR = 44100


def pluck(buf, f, start, length, amp):
    i0 = int(start * SR)
    L = int(length * SR)
    if i0 >= len(buf):
        return
    L = min(L, len(buf) - i0)
    tt = np.arange(L) / SR
    s = np.zeros(L)
    for h, ha in [(1, 1.0), (2, 0.42), (3, 0.22), (4, 0.12), (5, 0.06)]:
        s += ha * np.sin(2 * np.pi * f * h * tt + 0.3 * h)
    env = np.minimum(1, tt / 0.008) * np.exp(-tt * 2.2)
    env *= np.minimum(1, (L - np.arange(L)) / SR / 0.3)
    buf[i0:i0 + L] += s * env * amp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    dur = args.duration
    n = int(SR * dur)
    audio = np.zeros(n)
    chords = [
        [220, 261.63, 329.63, 440],
        [174.61, 220, 261.63, 349.23],
        [261.63, 329.63, 392, 523.25],
        [196, 246.94, 293.66, 392],
    ]
    chord_len = dur / len(chords)
    pos, k = 0.0, 0
    while pos < dur:
        chord = chords[int(pos / chord_len) % len(chords)]
        f = chord[k % 4]
        if k % 8 in (3, 7):
            f *= 2
        pluck(audio, f, pos, 2.2, 0.5 if k % 4 == 0 else 0.32)
        if k % 4 == 0:
            pluck(audio, chord[0] / 2, pos, 3.0, 0.28)
        pos += 0.6
        k += 1
    audio = audio / np.max(np.abs(audio)) * 0.22
    audio = np.convolve(audio, np.ones(3) / 3, mode="same")
    wav = Path(args.out).with_suffix(".wav")
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((audio * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav),
                    "-af", "lowpass=1800,aecho=0.7:0.3:180:0.15",
                    "-c:a", "aac", "-b:a", "128k", args.out], check=True)
    wav.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
