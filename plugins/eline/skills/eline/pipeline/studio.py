#!/usr/bin/env python3
"""Studio: zet een bewerkte reel klaar voor de Content Studio, precies volgens de video-afspraken
(content-studio-plugin/references/video-afspraken.md). Eline uploadt daarna wat hier klaarstaat naar Google Drive.

  PY pipeline/studio.py <project> [--versie N] [--vraag "..."] [--bron "<opname>"] [--motief naam]
      -> <project>/studio/storyboard/storyboard.json + beat-01.jpg ... (540 breed)
         <project>/studio/storyboard/kijkversie.mp4, alleen zolang er nog geen render is: de geknipte opname zonder
           effecten, net onder 10 MB, zodat de studio hem kan afspelen
         <project>/studio/edit-vN.mp4 (1080x1920, de render zelf) en edit-vN-telefoon.mp4 (720 breed, net onder 10 MB)
         <project>/studio/upload.json: per bestand de Drive-map (relatief), het mimetype en de file reference
           sha256:<hash>:<pad> voor create_file in de Drive-connector

  PY pipeline/studio.py <project> --notities <pad naar notities.json>
      -> print de notities per beat, met de tijd en de zin van elke beat erbij (voor @eline verwerk mijn notities)

  PY pipeline/studio.py --keuze <pad naar effecten-keuze.json> [--effecten <pad naar effecten.json>]
      -> print welke effecten aan staan en het motief (een aanbevolen effect in geen van beide lijsten staat aan,
         een effect uit Ontdekken alleen als het in "aan" staat)

Draai eerst storyboard.py (schrijft storyboard/beats.json en de frames) en render.py (renders/<naam>.mp4).
"""
import datetime
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_edit  # noqa: E402

# Aanbevolen staat aan tenzij de gebruiker hem uitzet; Ontdekken staat uit tot ze hem aanzet (KIT/fx/LIBRARY.md)
EFFECTEN = ["woord-ondertiteling", "haakje-titel", "haakje-achter-hoofd", "schermbeeld-pop", "pagina-scroll",
            "chatbalk-typen", "zachte-zoom", "cta-handschrift", "label", "nagemaakt-scherm"]
ONTDEKKEN = ["lijstje-afvinken", "getal-telt-op", "foto-polaroid"]


def T(E, x):
    return E.TOTAL if x == "end" else float(x)


def effect_at(E, a, b):
    """het effect dat het grootste deel van de beat bedekt; anders de ondertiteling"""
    best, cover = "woord-ondertiteling", 0.0
    cands = []
    for i, Bx in enumerate(getattr(E, "BOXES", [])):
        naam = Bx.get("effect") or ("haakje-titel" if i == 0 and Bx["at"] < 0.1 else "label")
        cands.append((Bx["at"], T(E, Bx["end"]), naam))
    for O in getattr(E, "OVERLAYS", []):
        cands.append((O["at"], T(E, O["end"]), O.get("effect", "schermbeeld-pop")))
    for F in getattr(E, "FX", []):
        cands.append((F["at"], T(E, F["end"]), F.get("effect", F["id"])))
    for za, zb, _ in getattr(E, "CAMERA", {}).get("zacht", []):
        cands.append((za, T(E, zb), "zachte-zoom"))
    for x0, x1, naam in cands:
        c = max(0.0, min(b, x1) - max(a, x0))
        if c > cover + 0.05:
            best, cover = naam, c
    return best


def geluid_at(E, a, b):
    s = [n for t, n, *_ in getattr(E, "SOUND", {}).get("sfx", []) if a - 0.05 <= t < b]
    return ", ".join(dict.fromkeys(s)) or "stem"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ref(path):
    p = os.path.abspath(path).replace("\\", "/")
    return f"sha256:{sha(path)}:{p}"


def export(project, versie, vraag, bron, motief):
    E = load_edit(project)
    E.TOTAL = json.load(open(os.path.join(project, "timeline.json")))["total"]
    sb = os.path.join(project, "storyboard")
    beats = json.load(open(os.path.join(sb, "beats.json")))
    out = os.path.join(project, "studio")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(os.path.join(out, "storyboard"))
    rij = []
    for k, p in enumerate(beats, 1):
        beeld = f"beat-{k:02d}.jpg"
        if p["beeld"]:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(sb, p["beeld"]), "-vf", "scale=540:-2",
                            "-q:v", "4", os.path.join(out, "storyboard", beeld)], check=True)
        rij.append({"nr": k, "van": p["van"], "tot": p["tot"], "zin": p["zin"], "effect": effect_at(E, p["van"], p["tot"]),
                    "geluid": geluid_at(E, p["van"], p["tot"]), "beeld": beeld})
    doc = {"versie": f"v{versie}", "gemaakt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "bron": bron or os.path.basename(E.SRC), "duur": round(E.TOTAL, 1), "stand": "lofi",
           "motief": motief or getattr(E, "MOTIEF", ""), "vraag": vraag or getattr(E, "VRAAG", ""), "beats": rij}
    json.dump(doc, open(os.path.join(out, "storyboard", "storyboard.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    renders = sorted(glob.glob(os.path.join(project, "renders", "*.mp4")), key=os.path.getmtime)
    full = [r for r in renders if not r.endswith("-phone.mp4")]
    files = []
    if full:
        src = full[-1]
        dst = os.path.join(out, f"edit-v{versie}.mp4")
        shutil.copy(src, dst)          # Eline: de render is de enige codering (CRF 15); niet nog een keer opslaan
        files.append(("", dst, "video/mp4"))
        tel = os.path.join(out, f"edit-v{versie}-telefoon.mp4")
        ph = src.replace(".mp4", "-phone.mp4")
        if not (os.path.exists(ph) and os.path.getmtime(ph) >= os.path.getmtime(src)):
            from qa import phone_copy  # de telefoonkopie die qa.py --phone maakt: 720 breed, net onder 10 MB
            ph = phone_copy(src, E)
        shutil.copy(ph, tel)
        files.append(("", tel, "video/mp4"))
    clean = os.path.join(project, "public", "clean.mp4")
    if not full and os.path.exists(clean):
        from qa import phone_copy
        kijk = os.path.join(out, "storyboard", "kijkversie.mp4")
        shutil.move(phone_copy(clean, E, top=2.5e6), kijk)  # klein houden: hij is om te kijken, en laadt zo sneller
        files.append(("storyboard", kijk, "video/mp4"))
    files.append(("storyboard", os.path.join(out, "storyboard", "storyboard.json"), "application/json"))
    for f in sorted(glob.glob(os.path.join(out, "storyboard", "beat-*.jpg"))):
        files.append(("storyboard", f, "image/jpeg"))
    up = [{"map": m, "titel": os.path.basename(f), "mimetype": t, "bestand": ref(f), "mb": round(os.path.getsize(f) / 1e6, 2)}
          for m, f, t in files]
    json.dump(up, open(os.path.join(out, "upload.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"klaar voor Drive: {out} ({len(rij)} beats, {len(up)} bestanden, lijst in upload.json)")


def notities(project, pad):
    beats = json.load(open(os.path.join(project, "storyboard", "beats.json")))
    N = json.load(open(pad))
    print(f"notities bij {N.get('voor', '?')} ({N.get('geschreven', '')})")
    if N.get("algemeen"):
        print(f"algemeen: {N['algemeen']}")
    for n in N.get("beats", []):
        b = beats[n["nr"] - 1] if 0 < n["nr"] <= len(beats) else None
        waar = f"{b['van']:.1f}-{b['tot']:.1f}s \"{b['zin'][:60]}\"" if b else "(beat bestaat niet meer)"
        print(f"beat {n['nr']} {waar}: {n['tekst']}")


def keuze(pad, effecten=None):
    K = json.load(open(pad, encoding="utf-8")) if pad and os.path.exists(pad) else {}
    uit = set(K.get("uit", []))
    aanbevolen = list(EFFECTEN)
    if effecten and os.path.exists(effecten):           # effecten.json: ook eigen effecten met "lijst": "aanbevolen"
        for e in json.load(open(effecten, encoding="utf-8")).get("effecten", []):
            if e.get("naam") and e.get("lijst", "aanbevolen") == "aanbevolen" and e["naam"] not in aanbevolen:
                aanbevolen.append(e["naam"])
    # aanbevolen: aan, tenzij uit; ontdekken: alleen als het in "aan" staat
    aan = [e for e in aanbevolen if e not in uit] + [e for e in K.get("aan", []) if e not in aanbevolen and e not in uit]
    print("aan: " + ", ".join(aan))
    kit = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fx")
    eigen = os.path.join(os.environ.get("ELINE_HOME") or os.path.expanduser("~/eline"), "fx")
    maken = [e for e in aan if os.path.isdir(os.path.join(kit, "bibliotheek", e)) and not os.path.isdir(os.path.join(eigen, e))]
    print("eerst maken: " + (", ".join(maken) or "geen"))     # KIT/fx/bibliotheek/BIBLIOTHEEK.md
    # wensen: gekozen in de studio (Bekijk alle effecten), maar nog niet gemaakt; niet gebruiken tot ze in effecten.json staan
    bekend = set(aanbevolen) | set(ONTDEKKEN)
    if effecten and os.path.exists(effecten):
        bekend |= {e.get("naam") for e in json.load(open(effecten, encoding="utf-8")).get("effecten", [])}
    wensen = [w for w in K.get("wensen", []) if isinstance(w, dict) and w.get("naam") and not w.get("weg") and w["naam"] not in bekend]
    print("wensen: " + ("geen" if not wensen else ""))
    for w in wensen:
        print("  - {}: {} | {} | als {}".format(w["naam"], w.get("titel", ""), w.get("uitleg", ""), w.get("wanneer") or "het past"))
    print("uit: " + (", ".join(sorted(uit)) or "geen"))
    print("motief: " + (K.get("motief") or "geen"))


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    if "--keuze" in a:
        return keuze(opt("--keuze"), opt("--effecten"))
    project = os.path.abspath(os.path.expanduser(a[0]))
    if "--notities" in a:
        return notities(project, opt("--notities"))
    export(project, int(opt("--versie", 1)), opt("--vraag", ""), opt("--bron", ""), opt("--motief", ""))


if __name__ == "__main__":
    main()
