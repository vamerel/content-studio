#!/usr/bin/env python3
"""Drie varianten van een effect (Eline, alleen in de setup): de gebruiker ziet A, B en C naast elkaar op haar eigen
opname en kiest. Rendert alleen een kort stukje, dus het duurt minuten, geen kwartier.

  PY pipeline/varianten.py stukje <project> --van <s> --tot <s> [--naam <korte-naam>]
      Knipt het stukje (uitvoertijd van <project>, 4 tot 8 seconden) uit de opname, zonder opnieuw te coderen, en
      maakt er een eigen project van: HOME/projects/<naam> (standaard <project>-varianten), met dezelfde uitsnede,
      de woorden (words.py) en het geknipte beeld (cut.py). Daarna schrijf je in dat project een gewone edit.py
      voor het stukje (tijden op het stukje zelf, vanaf 0).

  PY pipeline/varianten.py maak <stukje> <effect>
      Leest <stukje>/varianten/<effect>/A.py, B.py en C.py: Python-regels die onder edit.py komen (bijvoorbeeld een
      andere KARAOKE of een andere FX-regel). Optioneel per variant:
        VARIANT_CSS = "..."            extra opmaak voor deze variant (bijvoorbeeld een andere kleur of letter)
        de map <effect>/A-fx/<naam>/  vervangt <stukje>/fx/<naam>/ voor deze variant (andere waarden in fx.js)
      Rendert elke variant, zet ze naast elkaar met A, B en C erboven en schrijft
        <stukje>/varianten/<effect>/keuze.mp4   1080 breed, de drie naast elkaar, met het geluid van A, onder 15 MB
        <stukje>/varianten/<effect>/keuze.jpg   één beeld uit het midden
        <stukje>/varianten/<effect>/A.mp4 ...   elke variant los, 1080x1920
      edit.py en fx/ van het stukje staan daarna weer zoals ze waren.

  PY pipeline/varianten.py vergelijk <haar edit.mp4> <edit van Eline.mp4> <uit.mp4>
      De proefedit naast haar eigen bewerkte versie: links "Jouw edit", rechts "Eline", elk 540 breed, met het
      geluid van Eline. Voor 5. Reels/1. Reelstijl/Proefedit/vergelijking-vN.mp4.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS_ARG, HOME, PY, hf, load_edit  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def run(*args):
    subprocess.run([PY, os.path.join(HERE, args[0])] + list(args[1:]), check=True)


def stukje(a):
    project = os.path.abspath(os.path.expanduser(a[0]))
    van, tot = float(a[a.index("--van") + 1]), float(a[a.index("--tot") + 1])
    naam = a[a.index("--naam") + 1] if "--naam" in a else os.path.basename(project) + "-varianten"
    E = load_edit(project)
    woorden = json.load(open(os.path.join(project, "words.json"), encoding="utf-8"))
    binnen = [w for w in woorden if w["start"] >= van - 0.01 and w["end"] <= tot + 0.01 and "src" in w]
    if not binnen:
        sys.exit("geen woorden tussen --van en --tot: kies een stukje waarin ze praat")
    s0 = max(0.0, binnen[0]["src"] - 0.3)
    s1 = binnen[-1]["src"] + (binnen[-1]["end"] - binnen[-1]["start"]) + 0.4
    src = os.path.abspath(os.path.expanduser(E.SRC))
    werk = os.path.join(project, "work")
    os.makedirs(werk, exist_ok=True)
    clip = os.path.join(werk, "varianten-stukje" + os.path.splitext(src)[1])
    # zonder opnieuw te coderen: HDR, ritme en kwaliteit blijven zoals de opname (begint op het keyframe ervoor)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-to", f"{s1:.3f}", "-i", src, "-map", "0",
                    "-c", "copy", "-avoid_negative_ts", "make_zero", clip], check=True)
    doel = os.path.join(HOME, "projects", naam)
    if os.path.exists(os.path.join(doel, "edit.py")):
        sys.exit(f"{doel} bestaat al: kies een andere --naam")
    run("new.py", naam, clip, f"Varianten {E.TITLE}", "--mode", "lofi")
    pad = os.path.join(doel, "edit.py")
    tekst = open(pad, encoding="utf-8").read()
    duur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip],
                                capture_output=True, text=True).stdout.strip())
    tekst = re.sub(r"^KEEP = \[\]", f"KEEP = [(0.0, {duur:.2f})]", tekst, flags=re.M)
    tekst = re.sub(r"^FRAMES = .*$", f"FRAMES = {E.FRAMES!r}", tekst, flags=re.M)   # dezelfde uitsnede
    with open(pad, "w", encoding="utf-8") as fh:
        fh.write(tekst)
    run("words.py", doel)
    run("cut.py", doel)
    shutil.copy(os.path.join(doel, "assets", "aroll.mp4"), os.path.join(doel, "public", "clean.mp4"))
    print(doel)


def maak(a):
    sb = os.path.abspath(os.path.expanduser(a[0]))
    effect = a[1]
    map_ = os.path.join(sb, "varianten", effect)
    letters = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(map_, "?.py")))
    if len(letters) < 2:
        sys.exit(f"zet A.py, B.py en C.py in {map_}")
    pad, pub = os.path.join(sb, "edit.py"), os.path.join(sb, "public")
    basis = open(pad, encoding="utf-8").read()
    fxmap = os.path.join(sb, "fx")
    reserve = os.path.join(sb, "work", "fx-reserve")
    shutil.rmtree(reserve, ignore_errors=True)
    if os.path.isdir(fxmap):
        shutil.copytree(fxmap, reserve)
    clips = []
    try:
        for x in letters:
            with open(pad, "w", encoding="utf-8") as fh:
                fh.write(basis + "\n\n# ---- variant " + x + "\n" + open(os.path.join(map_, x + ".py"), encoding="utf-8").read())
            eigen = os.path.join(map_, x + "-fx")
            if os.path.isdir(eigen):
                for d in os.listdir(eigen):
                    shutil.rmtree(os.path.join(fxmap, d), ignore_errors=True)
                    shutil.copytree(os.path.join(eigen, d), os.path.join(fxmap, d))
            E = load_edit(sb)
            run("mix.py", sb)
            run("build.py", sb)
            # VARIANT_CSS neemt build.py zelf mee, na de reelstijl en eigen.css
            uit = os.path.join(map_, x + ".mp4")
            ruw = os.path.join(sb, "renders", f"variant-{effect}-{x}.mp4")
            os.makedirs(os.path.dirname(ruw), exist_ok=True)
            hf(["render", "-q", "looks", "--fps", FPS_ARG, "--sdr", "--quiet", "-o",
                os.path.relpath(ruw, pub)], pub)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", ruw, "-i", os.path.join(pub, "master.wav"), "-map",
                            "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                            "-movflags", "+faststart", uit], check=True)
            os.remove(ruw)
            if os.path.isdir(reserve):                      # fx/ terug zoals hij was, voor de volgende variant
                shutil.rmtree(fxmap, ignore_errors=True)
                shutil.copytree(reserve, fxmap)
            clips.append((x, uit))
            print(f"variant {x}: {uit}")
    finally:
        with open(pad, "w", encoding="utf-8") as fh:
            fh.write(basis)
        if os.path.isdir(reserve):
            shutil.rmtree(fxmap, ignore_errors=True)
            shutil.copytree(reserve, fxmap)
            shutil.rmtree(reserve, ignore_errors=True)
        shutil.rmtree(os.path.join(pub, "snapshots"), ignore_errors=True)
    naast_elkaar(clips, map_)


def balk_maken(namen, w, pad, hoogte=96, maat=56):
    """een donkere balk met een naam boven elke kolom"""
    from PIL import Image, ImageDraw, ImageFont
    balk = Image.new("RGB", (w * len(namen), hoogte), (20, 20, 20))
    d = ImageDraw.Draw(balk)
    try:
        f = ImageFont.load_default(size=maat)
    except TypeError:                                   # oude Pillow
        f = ImageFont.load_default()
    for i, x in enumerate(namen):
        l, t, r, b = d.textbbox((0, 0), x, font=f)
        d.text((i * w + (w - (r - l)) / 2, (hoogte - (b - t)) / 2 - t), x, fill=(255, 255, 255), font=f)
    balk.save(pad)


def vergelijk(a):
    haar, eline, uit = (os.path.abspath(os.path.expanduser(x)) for x in a[:3])
    balkpad = os.path.splitext(uit)[0] + "-balk.png"
    balk_maken(["Jouw edit", "Eline"], 540, balkpad, 80, 44)
    vak = "scale=540:960:force_original_aspect_ratio=decrease:flags=lanczos,pad=540:960:(ow-iw)/2:(oh-ih)/2,setsar=1"
    graaf = f"[0:v]{vak}[a];[1:v]{vak}[b];[a][b]hstack=inputs=2[rij];[2:v][rij]vstack=inputs=2[uit]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", haar, "-i", eline, "-i", balkpad, "-filter_complex", graaf,
                    "-map", "[uit]", "-map", "1:a?", "-c:v", "libx264", "-crf", "28", "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", uit],
                   check=True)
    os.remove(balkpad)
    print(f"vergelijking: {uit} ({os.path.getsize(uit) / 1e6:.1f} MB)")


def naast_elkaar(clips, map_):
    """de varianten naast elkaar (elk 360x640), met een balk met de letters erboven"""
    n = len(clips)
    w = 1080 // n
    balkpad = os.path.join(map_, "balk.png")
    balk_maken([x for x, _ in clips], w, balkpad)
    h = w * 16 // 9 // 2 * 2
    ins = []
    for _, p in clips:
        ins += ["-i", p]
    ins += ["-i", balkpad]
    schaal = "".join(f"[{i}:v]scale={w}:{h}:flags=lanczos,setsar=1[v{i}];" for i in range(n))
    graaf = schaal + "".join(f"[v{i}]" for i in range(n)) + f"hstack=inputs={n}[rij];[{n}:v][rij]vstack=inputs=2[uit]"
    keuze = os.path.join(map_, "keuze.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", graaf, "-map", "[uit]", "-map", "0:a?",
                    "-c:v", "libx264", "-crf", "24", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-b:a", "128k", "-shortest", "-movflags", "+faststart", keuze], check=True)
    duur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", keuze],
                                capture_output=True, text=True).stdout.strip())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{duur / 2:.2f}", "-i", keuze, "-frames:v", "1", "-q:v", "3",
                    os.path.join(map_, "keuze.jpg")], check=True)
    os.remove(balkpad)
    mb = os.path.getsize(keuze) / 1e6
    print(f"keuze: {keuze} ({mb:.1f} MB)")
    print(f"beeld: {os.path.join(map_, 'keuze.jpg')}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("stukje", "maak", "vergelijk"):
        sys.exit(__doc__)
    {"stukje": stukje, "maak": maak, "vergelijk": vergelijk}[sys.argv[1]](sys.argv[2:])
