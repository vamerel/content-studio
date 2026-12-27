#!/usr/bin/env python3
"""Knip: stelt de knippen voor (KEEP en J_LEADS in edit.py) uit de pauzes in de opname, in het tempo van de reelstijl.

Zo blijft het natuurlijk:
  - niet elke pauze gaat weg: een pauze tot een bepaalde lengte blijft staan (adem, nadruk), een langere wordt
    ingekort tot een vaste lengte;
  - om elke knip blijft ongeveer 0,1 s marge: na het laatste woord en voor het volgende woord, zodat er geen halve
    woorden, ingeslikte medeklinkers of afgekapte ademhalingen zijn;
  - het beeld wisselt pas vlak voor het volgende woord (J_LEADS), zodat de mond nooit beweegt op een ander woord.

Tempo (style.json "tempo", of TEMPO in edit.py): rustig, normaal (standaard) of snel.

  tempo     een pauze blijft tot   een langere wordt
  rustig    0,80 s                 0,55 s
  normaal   0,50 s                 0,32 s
  snel      0,32 s                 0,22 s

Pauzes meet het script zelf aan het geluid (het ruisniveau van deze opname, niet een vaste drempel). Staat er een
words.json van de hele opname (KEEP = [(0, duur)] en words.py gedraaid), dan valt een knip nooit binnen een woord en
meldt het script mogelijke dubbele takes (een zin die opnieuw begint). Die haal je zelf weg: kijk naar de woorden.

Run: PY pipeline/knip.py <project> [--tempo rustig|normaal|snel] [--schrijf]
     --schrijf zet KEEP en J_LEADS in edit.py (anders alleen tonen). Schrijft ook work/knip.json.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, load_edit, project_arg  # noqa: E402

TEMPO = {"rustig": (0.80, 0.55), "normaal": (0.50, 0.32), "snel": (0.32, 0.22)}
MARGE = 0.10          # minimaal geluid na het laatste woord en voor het volgende
MIN_STUK = 0.9        # het kortste stuk beeld tussen twee knippen
WIN = 0.01            # meetvenster 10 ms


def envelope(src):
    """het volume van de opname per 10 ms, in dB"""
    sr = 16000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    n = int(sr * WIN)
    k = len(pcm) // n
    rms = np.sqrt((pcm[:k * n].reshape(k, n) ** 2).mean(axis=1) + 1e-12)
    return 20 * np.log10(rms), k * WIN


def pauses(db, min_len=0.18):
    """stukken stilte: onder de drempel tussen het ruisniveau en de stem van deze opname"""
    floor, voice = np.percentile(db, 10), np.percentile(db, 90)
    thr = floor + max(6.0, 0.30 * (voice - floor))
    quiet = db < thr
    # een korte piek (tik, klik) midden in een stilte breekt de stilte niet
    sm = np.convolve(quiet.astype(float), np.ones(5) / 5, mode="same") > 0.6
    out, start = [], None
    for i, q in enumerate(sm):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * WIN >= min_len:
                out.append((start * WIN, i * WIN))
            start = None
    if start is not None and (len(sm) - start) * WIN >= min_len:
        out.append((start * WIN, len(sm) * WIN))
    return out, thr


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def main():
    project = project_arg()
    E = load_edit(project)
    a = sys.argv[2:]
    tempo = a[a.index("--tempo") + 1] if "--tempo" in a else (getattr(E, "TEMPO", None) or E.MODE.get("tempo") or _style_tempo())
    if tempo not in TEMPO:
        sys.exit(f"tempo '{tempo}' bestaat niet: kies rustig, normaal of snel")
    blijft, wordt = TEMPO[tempo]
    db, dur = envelope(E.SRC)
    stil, thr = pauses(db)

    # woorden van de hele opname (als die er zijn): een knip mag nooit binnen een woord vallen
    words = []
    wp = os.path.join(project, "words.json")
    full = len(E.KEEP) == 1 and E.KEEP[0][0] <= 0.05 and E.KEEP[0][1] >= dur - 0.3
    if os.path.exists(wp) and full:
        words = [(w["src"], w["src"] + (w["end"] - w["start"]), w["text"]) for w in json.load(open(wp))]

    def in_word(t):
        return any(s + 0.02 < t < e - 0.02 for s, e, _ in words)

    # begin en eind: 0,1 s voor het eerste geluid, 0,12 s na het laatste
    first = stil[0][1] if stil and stil[0][0] <= 0.02 else 0.0           # het eerste geluid na de stilte bij de start
    last = stil[-1][0] if stil and stil[-1][1] >= dur - 0.02 else dur     # het laatste geluid voor de stilte aan het eind
    if words:
        first, last = min(first, words[0][0]), max(last, words[-1][1])
    keep_from, keep_to = max(0.0, first - MARGE), min(dur, last + 0.12)

    # de pauzes tussen woorden: met woorden het gat tussen twee woorden (daar zit vaak een ademhaling in), zonder woorden
    # de gemeten stiltes. Is een pauze langer dan het tempo toestaat, dan gaat er een stuk uit het stilste deel ervan,
    # zodat de ademhaling heel blijft en er om de knip echte stilte zit.
    if words:
        gaten = [(words[i][1], words[i + 1][0]) for i in range(len(words) - 1)]
    else:
        gaten = list(stil)
    cuts = []          # (bron_van, bron_tot, tijd tot het volgende woord): het stuk dat eruit gaat
    for g0, g1 in gaten:
        if g0 <= first or g1 >= last or g1 - g0 <= blijft:
            continue
        teveel = (g1 - g0) - wordt
        stukken = []
        for s0, s1 in stil:                                  # de stille stukken binnen deze pauze (tussen adem en woord)
            c0 = max(s0 + 0.04, g0 + MARGE)
            c1 = min(s1 - 0.04, g1 - MARGE)
            if c1 - c0 >= 0.08:
                stukken.append((c0, c1))
        gekozen = []
        for c0, c1 in sorted(stukken, key=lambda x: x[0] - x[1]):   # het langste stille stuk eerst
            if teveel < 0.08:
                break
            weg = min(teveel, c1 - c0)
            mid = (c0 + c1) / 2                               # uit het midden van het stille stuk
            c0, c1 = max(c0, mid - weg / 2), min(c1, mid + weg / 2)
            if c1 - c0 < 0.08 or in_word(c0) or in_word(c1):
                continue
            gekozen.append((c0, c1))
            teveel -= c1 - c0
        for c0, c1 in sorted(gekozen):
            nxt = min([g1] + [x0 for x0, _ in gekozen if x0 > c1])      # wat er na deze knip komt: woord of volgende knip
            cuts.append((round(c0, 3), round(c1, 3), round(g1 - c1 if nxt == g1 else 1.0, 3)))

    # geen stukje beeld korter dan MIN_STUK tussen twee knippen: twee snelle sprongen achter elkaar zie je meteen.
    # Dan blijft alleen de grootste van de twee knippen.
    cuts.sort()
    changed = True
    while changed:
        changed = False
        for i in range(len(cuts) - 1):
            if cuts[i + 1][0] - cuts[i][1] < MIN_STUK:
                drop = i if cuts[i][1] - cuts[i][0] < cuts[i + 1][1] - cuts[i + 1][0] else i + 1
                cuts.pop(drop)
                changed = True
                break

    keep, leads, t = [], [], keep_from
    for c0, c1, voor in cuts:
        keep.append((round(t, 3), c0))
        # het beeld wisselt een beeldje voor het volgende woord, nooit later: de J-cut van de stand, maar korter dan de marge
        leads.append(round(max(0.0, min(E.J_LEAD, voor - 1.0 / FPS)), 3))
        t = c1
    keep.append((round(t, 3), round(keep_to, 3)))

    weg = sum(c1 - c0 for c0, c1, _ in cuts) + keep_from + (dur - keep_to)
    print(f"tempo {tempo}: een pauze tot {blijft:.2f} s blijft, een langere wordt {wordt:.2f} s; marge {MARGE:.2f} s")
    print(f"drempel stilte {thr:.1f} dB; {len(stil)} pauzes gemeten, {len(cuts)} knippen")
    print(f"opname {dur:.1f} s -> reel {dur - weg:.1f} s ({weg:.1f} s eruit)")
    print("KEEP =", keep)
    print("J_LEADS =", leads)

    # mogelijke dubbele takes: dezelfde drie woorden die binnen 15 s opnieuw een zin beginnen
    takes = []
    if words:
        starts = [i for i in range(len(words)) if i == 0 or words[i][0] - words[i - 1][1] > 0.45]
        for j in starts:
            key = [norm(w[2]) for w in words[j:j + 3]]
            if len(key) < 3 or not all(key):
                continue
            for i in starts:
                if i < j and 0 < words[j][0] - words[i][0] < 15 and [norm(w[2]) for w in words[i:i + 3]] == key:
                    takes.append((words[i][0], words[j][0], " ".join(w[2] for w in words[j:j + 6])))
        for s0, s1, zin in takes:
            print(f"mogelijk dubbele take: bron {s0:.2f} en opnieuw {s1:.2f} \"{zin} ...\": haal {s0:.2f}-{s1 - 0.12:.2f} weg als de tweede goed is")

    json.dump({"tempo": tempo, "keep": keep, "j_leads": leads, "knippen": [c[:2] for c in cuts],
               "dubbele_takes": takes, "drempel_db": round(float(thr), 1)},
              open(os.path.join(project, "work", "knip.json"), "w"), indent=1)
    if "--schrijf" in a:
        path = os.path.join(project, "edit.py")
        text = open(path).read()
        line_k = f"KEEP = {keep}   # knip.py, tempo {tempo}"
        line_j = f"J_LEADS = {leads}   # knip.py: het beeld wisselt vlak voor het volgende woord"
        text = re.sub(r"^KEEP\s*=.*$", lambda m: line_k, text, count=1, flags=re.M)
        if re.search(r"^J_LEADS\s*=", text, re.M):
            text = re.sub(r"^J_LEADS\s*=.*$", lambda m: line_j, text, count=1, flags=re.M)
        else:
            text = re.sub(r"^(KEEP\s*=.*)$", lambda m: m.group(1) + "\n" + line_j, text, count=1, flags=re.M)
        open(path, "w").write(text)
        print("KEEP en J_LEADS staan in edit.py")


def _style_tempo():
    from common import HOME
    p = os.path.join(HOME, "style", "style.json")
    try:
        return json.load(open(p)).get("tempo") or "normaal"
    except (OSError, ValueError):
        return "normaal"


if __name__ == "__main__":
    main()
