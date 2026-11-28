"""Generate one continuous narration take with Kokoro-82M (Apache-2.0, local, free).

Usage:
    python scripts/voice_kokoro.py script.md narration.wav [--voice am_michael] [--speed 1.0]

The script file holds one beat per line. Lines starting with '#' and blank
lines are ignored. A short natural pause is inserted between beats.
"""
import argparse
import os
import sys

import numpy as np
import soundfile as sf
from kokoro import KPipeline

SAMPLE_RATE = 24000


def read_beats(path: str) -> list[str]:
    with open(path, encoding="utf-8") as f:
        lines = [ln.strip() for ln in f]
    return [ln for ln in lines if ln and not ln.startswith("#")]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("script")
    p.add_argument("out")
    p.add_argument("--voice", default="am_michael")
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--pause", type=float, default=0.22, help="seconds of silence between beats")
    a = p.parse_args()

    if not 0.92 <= a.speed <= 1.08:
        print("speed must stay within 0.92-1.08 for natural delivery", file=sys.stderr)
        return 2

    beats = read_beats(a.script)
    if not beats:
        print("script is empty", file=sys.stderr)
        return 2

    pipe = KPipeline(lang_code="a")  # 'a' = American English
    gap = np.zeros(int(a.pause * SAMPLE_RATE), dtype=np.float32)
    parts: list[np.ndarray] = []
    for i, beat in enumerate(beats):
        for _, _, audio in pipe(beat, voice=a.voice, speed=a.speed):
            if audio is None:
                continue
            arr = audio.cpu().numpy() if hasattr(audio, "cpu") else np.asarray(audio)
            parts.append(arr.astype(np.float32))
        if i < len(beats) - 1:
            parts.append(gap)

    out = np.concatenate(parts)
    tmp = a.out + ".tmp.wav"
    sf.write(tmp, out, SAMPLE_RATE)
    os.replace(tmp, a.out)
    print(f"{a.out}: {len(out) / SAMPLE_RATE:.2f}s voice={a.voice} speed={a.speed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
