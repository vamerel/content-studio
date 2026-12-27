#!/usr/bin/env python3
"""Words: per-range word timings with faster-whisper (word timestamps), mapped onto the output timeline.

Each kept range is transcribed on its own so word times stay honest across the cuts. edit.PROMPT should name the
people, products and numbers in the script; edit.FIXES maps known mishearings to the real word.
Eline: the creator's word list (HOME/style/woordenlijst.txt: names and trade words, and 'misheard = right' lines) is
added to both, for every reel: the creator fills it once, the captions spell her names right from the first take.
Writes <project>/words.json: [{text, start, end, src}] (start/end on the output timeline, src = source time).
Run: PY pipeline/words.py <project>
"""
import json
import os
import subprocess
import zlib
import sys

import numpy as np
from scipy.io import wavfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import fix_word, load_edit, project_arg, woordenlijst  # noqa: E402
from cut import plan  # noqa: E402


def main():
    project = project_arg()
    E = load_edit(project)
    from faster_whisper import WhisperModel
    segs, _ = plan(E)
    hints, wl_fixes = woordenlijst()
    fixes = {**wl_fixes, **E.FIXES}                       # edit.py wins over the word list
    prompt = ", ".join(x for x in [E.PROMPT.strip().rstrip(".")] + [h for h in hints if h not in E.PROMPT] if x)
    work = os.path.join(project, "work", "whisper")
    os.makedirs(work, exist_ok=True)
    # Eline: the whole take is transcribed once (Whisper hears every sentence in its context; per range it misheard
    # short ranges), then every word lands in the kept range it belongs to. Cuts sit in pauses, so no word is split;
    # words in a removed take drop out. A new word list or a new source transcribes again.
    cache_path = os.path.join(work, "fw_full.json")
    key = f"{os.path.abspath(E.SRC)}|{zlib.crc32(prompt.encode()):x}|{getattr(E, 'TAAL', 'nl')}"
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}
    if cache.get("key") != key:
        print("transcribing with Whisper medium (the very first run downloads it, about 1.5 GB) ...", flush=True)
        model = WhisperModel("medium", compute_type="int8")
        wav = os.path.join(work, "full.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", E.SRC, "-vn", "-ar", "16000", "-ac", "1", wav], check=True)
        sr, pcm = wavfile.read(wav)                       # samples, not a path: av 19 broke faster-whisper's decoder
        out, _ = model.transcribe(pcm.astype(np.float32) / 32768.0, language=getattr(E, "TAAL", "nl"), word_timestamps=True,
                                  vad_filter=False, initial_prompt=prompt or None, condition_on_previous_text=False)
        ws = []
        for sg in out:
            for w in sg.words:
                t = w.word.strip()
                if ws and ((t[:1] in "-." and len(t) > 1 and t[1:2].isdigit())     # "1" + ".6%" -> "1.6%"
                           or (t[:1] == "-" and t[1:2].isalpha())):                # "Notion" + "-lijst" -> "Notion-lijst"
                    ws[-1][2] += t
                    ws[-1][1] = round(w.end, 3)
                    continue
                ws.append([round(w.start, 3), round(w.end, 3), t])
        cache = {"key": key, "words": ws}
        json.dump(cache, open(cache_path, "w"), indent=1)
    words, dropped = [], []
    for a, b, t in cache["words"]:
        mid = (a + b) / 2
        g = next((g for g in segs if g["s"] - 0.05 <= mid <= g["e"] + 0.05), None)
        if g is None:
            dropped.append(t)
            continue
        a2, b2 = max(a, g["s"]), min(b, g["e"])
        words.append({"text": fix_word(t, fixes), "start": round(a2 - g["s"] + g["out"], 3),
                      "end": round(max(a2 + 0.02, b2) - g["s"] + g["out"], 3), "src": round(a2, 3)})
    if dropped:
        print(f"{len(dropped)} words fall in a removed take: {' '.join(dropped)[:200]}")
    json.dump(words, open(os.path.join(project, "words.json"), "w"), indent=1)
    print(" ".join(f"{w['text']}@{w['start']:.2f}" for w in words))


if __name__ == "__main__":
    main()
