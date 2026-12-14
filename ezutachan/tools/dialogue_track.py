"""Join ElevenLabs voice lines (narration + several speakers) into one voice track with exact word timings.

    python ezutachan/tools/dialogue_track.py <clip_dir> <lines.json> [audio_dir]

lines.json: {"tail": 0.35 (optional silence after the last line, s),
             "lines": [{"id", "speaker", "kind": "narration"|"dialogue"|"thought", "file", "text",
                        "words": [[word, start, end], ...], "gap": 0.25 (optional pause before the line)}]}
Word times are seconds inside each line's own file. The ElevenLabs connector returns audio only, so fill them
with `python ezutachan/tools/align_lines.py <lines.json>` (free, offline) after downloading the lines.

Writes, in <clip_dir>:
  audio/vo.wav      48 kHz mono, every line levelled to the same loudness, lines joined in order
  timings.json      {"words", "times", "duration", "lines": [{id, speaker, kind, t0, t1, w0, w1, text}]}
                    (plan_story uses "lines" for lip sync: only "dialogue" lines move a mouth)
  script.txt        the spoken text
Nothing is sped up or slowed down: the real voice decides the timing.
"""
import json
import os
import re
import subprocess
import sys
import wave

import numpy as np

SR = 48000
TARGET_DB = -20.0          # loudness of the speech parts of every line (RMS dBFS), before the final master


def load(path):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def speech_rms(a):
    hop = SR // 50
    m = len(a) // hop
    if m == 0:
        return 1e-4
    r = np.sqrt((a[:m * hop].reshape(m, hop) ** 2).mean(1))
    loud = r[r > r.max() * 0.1]
    return float(np.sqrt((loud ** 2).mean())) if len(loud) else float(r.max() or 1e-4)


def main():
    clip, spec = sys.argv[1], sys.argv[2]
    adir = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(os.path.abspath(spec))
    L = json.load(open(spec, encoding="utf8"))["lines"]
    os.makedirs(os.path.join(clip, "audio"), exist_ok=True)
    track, words, times, lines = [], [], [], []
    t = 0.0
    for k, ln in enumerate(L):
        a = load(os.path.join(adir, ln["file"]))
        ws = [w for w in ln["words"] if not re.fullmatch(r"\[.*\]", w[0])]       # drop [audio tags]
        start = max(0.0, ws[0][1] - 0.06)                                       # trim lead-in silence
        end = min(len(a) / SR, ws[-1][2] + 0.18)
        a = a[int(start * SR): int(end * SR)]
        a *= 10 ** ((TARGET_DB - 20 * np.log10(speech_rms(a))) / 20)
        fade = int(0.01 * SR)
        a[:fade] *= np.linspace(0, 1, fade)
        a[-fade:] *= np.linspace(1, 0, fade)
        if k:
            gap = float(ln.get("gap", 0.25))
            track.append(np.zeros(int(gap * SR), np.float32))
            t += gap
        w0 = len(words)
        for w, s, e in ws:
            words.append(w)
            times.append([round(t + s - start, 3), round(t + e - start, 3)])
        dur = len(a) / SR
        lines.append(dict(id=ln.get("id", "l%d" % (k + 1)), speaker=ln["speaker"], kind=ln.get("kind", "narration"),
                          t0=round(t, 3), t1=round(t + dur, 3), w0=w0, w1=len(words),
                          text=" ".join(w for w, _, _ in ws)))
        track.append(a)
        t += dur
    tail = np.zeros(int(float(json.load(open(spec, encoding="utf8")).get("tail", 0.35)) * SR), np.float32)
    v = np.concatenate(track + [tail])
    v = np.clip(v, -1, 1)
    w = wave.open(os.path.join(clip, "audio", "vo.wav"), "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((v * 32767).astype(np.int16).tobytes()); w.close()
    duration = round(len(v) / SR, 3)
    json.dump(dict(words=words, times=times, duration=duration, lines=lines),
              open(os.path.join(clip, "timings.json"), "w"), indent=1)
    open(os.path.join(clip, "script.txt"), "w", encoding="utf8").write(" ".join(l["text"] for l in lines) + "\n")
    print("voice track: %.2f s, %d lines, %d words -> %s" % (duration, len(lines), len(words), clip))


if __name__ == "__main__":
    main()
