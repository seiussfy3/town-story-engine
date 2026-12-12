"""Fill in word timings for ElevenLabs voice lines, free and offline (pocketsphinx forced alignment).

    python ezutachan/tools/align_lines.py <lines.json> [audio_dir] [--force] [--check]

The ElevenLabs connector gives back the audio file but no word timings, so after the voice lines are downloaded
this script aligns each line's known text to its own audio and writes "words": [[word, start, end], ...]
(seconds inside that line's file) into lines.json. dialogue_track.py then builds the voice track and captions.

- Lines that already have "words" are left alone unless --force.
- --check aligns every line but writes nothing: it prints how far the new times are from the stored ones.
- Nothing is cut, sped up or slowed down: times refer to the original file.
- Words the aligner misses are spread over the gap by syllables (logged). If more than 20 % of a line is missed
  the line is reported as FAILED and left unchanged, so a bad timing never slips through silently.
"""
import difflib
import json
import os
import re
import subprocess
import sys

import numpy as np

ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
        "seventeen eighteen nineteen").split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()
L1 = dict(a="AE", b="B", c="K", d="D", e="EH", f="F", g="G", h="HH", i="IH", j="JH", k="K", l="L", m="M", n="N",
          o="OW", p="P", q="K", r="R", s="S", t="T", u="AH", v="V", w="W", x="K S", y="Y", z="Z")
L2 = dict(sh="SH", ch="CH", th="TH", ph="F", ck="K", ng="NG", ee="IY", oo="UW", ou="AW", ow="OW", ai="EY", ay="EY",
          ea="IY", oa="OW", oi="OY", oy="OY", qu="K W")


def num(n):
    if n < 20:
        return [ONES[n]]
    if n < 100:
        return [TENS[n // 10]] + ([ONES[n % 10]] if n % 10 else [])
    if n < 1000:
        return [ONES[n // 100], "hundred"] + (num(n % 100) if n % 100 else [])
    if n < 10 ** 6:
        return num(n // 1000) + ["thousand"] + (num(n % 1000) if n % 1000 else [])
    return num(n // 10 ** 6) + ["million"] + (num(n % 10 ** 6) if n % 10 ** 6 else [])


def spoken(tok):
    """caption word -> the plain words a speaker says for it ("$20" -> twenty dollars)."""
    tok = tok.lower().replace("’", "'")
    out = []
    for part in re.split(r"[-—/]", tok):
        part = re.sub(r"[^a-z0-9'$%]", "", part)
        m = re.fullmatch(r"(\$?)(\d+)(%?)(st|nd|rd|th|s)?", part)
        if m:
            out += num(int(m.group(2))) + (["dollars"] if m.group(1) else []) + (["percent"] if m.group(3) else [])
        elif part:
            out.append(part)
    return [re.sub(r"[^a-z']", "", p) for p in out if re.sub(r"[^a-z']", "", p)]


def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    return max(1, len(re.findall(r"[aeiouy]+", re.sub(r"e$", "", w) if len(w) > 3 else w)))


def g2p(w):
    w = re.sub(r"[^a-z]", "", w)
    o, i = [], 0
    while i < len(w):
        if w[i:i + 2] in L2:
            o.append(L2[w[i:i + 2]])
            i += 2
        else:
            if not (w[i] == "e" and i == len(w) - 1 and len(w) > 3):
                o.append(L1[w[i]])
            i += 1
    return " ".join(o) or "AH"


def pcm16k(path):
    return subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                          capture_output=True, check=True).stdout


def _pass(data, toks, offset=0.0):
    """One forced-alignment pass of toks over 16 kHz PCM bytes -> list of [start, end] or None per token."""
    from pocketsphinx import Decoder
    d = Decoder(samprate=16000, loglevel="FATAL", beam=1e-300, wbeam=1e-200, pbeam=1e-300, maxhmmpf=-1, maxwpf=-1)
    seq = []
    for i, t in enumerate(toks):
        for p in spoken(t):
            if d.lookup_word(p) is None:
                q = re.sub(r"[^a-z]", "", p)
                if q and d.lookup_word(q) is None:
                    d.add_word(q, g2p(q), True)
                p = q
            if p:
                seq.append((i, p))
    if not seq or len(data) < 3200:
        return [None] * len(toks)
    d.set_align_text(" ".join(p for _, p in seq))
    d.start_utt()
    d.process_raw(data, full_utt=True)
    d.end_utt()
    segs = [(re.sub(r"\(\d+\)$", "", s.word), s.start_frame / 100, s.end_frame / 100) for s in (d.seg() or [])
            if not s.word.startswith("<") and s.word != "(NULL)"]
    T = [None] * len(toks)
    sm = difflib.SequenceMatcher(None, [p for _, p in seq], [s[0] for s in segs], autojunk=False)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            ti = seq[i + k][0]
            s, e = segs[j + k][1], segs[j + k][2]
            s, e = s + offset, e + offset
            T[ti] = [s, e] if T[ti] is None else [T[ti][0], e]
    return T


def align(path, text):
    """-> ([[word, start, end], ...], missed_count). Words keep their script spelling and punctuation."""
    toks = [w for w in text.split() if not re.fullmatch(r"\[.*\]", w) and spoken(w)]
    data = pcm16k(path)
    dur = len(data) / 2 / 16000
    T = _pass(data, toks)
    for _ in range(3):                        # the aligner sometimes gives up after a pause: re-align each gap alone
        i, again = 0, False
        while i < len(toks):
            if T[i]:
                i += 1
                continue
            j = i
            while j < len(toks) and not T[j]:
                j += 1
            s = T[i - 1][1] if i else 0.0
            e = T[j][0] if j < len(toks) else dur
            sub = _pass(data[int(s * 16000) * 2:int(e * 16000) * 2], toks[i:j], s)
            if any(sub):
                T[i:j] = sub
                again = True
            i = j
        if not again:
            break
    missed = sum(1 for x in T if x is None)
    W = np.array([sum(syl(p) + 0.12 * len(p) for p in spoken(t)) + 0.3 for t in toks])
    i = 0
    while i < len(toks):                      # spread missed words over their gap by syllables
        if T[i]:
            i += 1
            continue
        j = i
        while j < len(toks) and not T[j]:
            j += 1
        s = T[i - 1][1] if i else 0.0
        e = T[j][0] if j < len(toks) else dur
        t = s
        for k in range(i, j):
            dd = (e - s) * W[k] / W[i:j].sum()
            T[k] = [t, t + dd]
            t += dd
        i = j
    # snap to the real audio: a word never starts or ends inside silence (the aligner tends to start the first word
    # early and to stretch words over pauses)
    a = np.frombuffer(data, np.int16).astype(np.float32) / 32768
    hop = 160
    env = np.sqrt((a[:len(a) // hop * hop].reshape(-1, hop) ** 2).mean(1)) if len(a) >= hop else np.zeros(1)
    db = 20 * np.log10(env + 1e-7)
    quiet = np.append(db < db.max() - 38, False)
    gaps, s0 = [], None
    for k, v in enumerate(quiet):
        if v and s0 is None:
            s0 = k
        if not v and s0 is not None:
            if k - s0 >= 8:
                gaps.append((s0 * 0.01, k * 0.01))
            s0 = None
    for x in T:
        for g0, g1 in gaps:
            if g0 <= x[0] < g1 and x[1] > g1:
                x[0] = g1 - 0.02
            if g0 < x[1] <= g1 and x[0] < g0:
                x[1] = g0 + 0.04
    return [[w, round(float(a), 3), round(float(b), 3)] for w, (a, b) in zip(toks, T)], missed


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force, check = "--force" in sys.argv, "--check" in sys.argv
    spec = args[0]
    adir = args[1] if len(args) > 1 else os.path.dirname(os.path.abspath(spec))
    data = json.load(open(spec, encoding="utf8"))
    bad = 0
    for ln in data["lines"]:
        if ln.get("words") and not (force or check):
            print("%-6s kept (already has word times)" % ln["id"])
            continue
        words, missed = align(os.path.join(adir, ln["file"]), ln["text"])
        n = max(1, len(words))
        if missed > 0.2 * n:
            print("%-6s FAILED: aligner missed %d of %d words, line left unchanged" % (ln["id"], missed, n))
            bad += 1
            continue
        if check and ln.get("words"):
            old = [w for w in ln["words"] if not re.fullmatch(r"\[.*\]", w[0])]
            if len(old) == len(words):
                diff = [abs(a[1] - b[1]) for a, b in zip(old, words)]
                print("%-6s %d words, start-time difference vs stored: median %.3f s, max %.3f s, missed %d"
                      % (ln["id"], n, float(np.median(diff)), max(diff), missed))
            else:
                print("%-6s %d words (stored %d), missed %d" % (ln["id"], n, len(old), missed))
            continue
        ln["words"] = words
        print("%-6s aligned %d words, missed %d" % (ln["id"], n, missed))
    if not check:
        json.dump(data, open(spec, "w", encoding="utf8"), indent=1, ensure_ascii=False)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
