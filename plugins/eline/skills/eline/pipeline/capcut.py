#!/usr/bin/env python3
"""CapCut-pakket (Eline): losse lagen van een edit, zodat de gebruiker hem in CapCut zelf verder kan afmaken.

  PY pipeline/capcut.py <project> [--alleen-srt]
      -> <project>/studio/capcut/video.mp4        de geknipte video met zoom, kleur en geluid, zonder tekst of effecten
         <project>/studio/capcut/effecten.mov     alle effecten, labels en het haakje als doorzichtige laag (ProRes 4444)
         <project>/studio/capcut/ondertitels.srt  de ondertitels als tekst, te bewerken in CapCut

Alles is even lang als de reel en begint op 0:00: in CapCut de video onderaan, effecten.mov erboven, de ondertitels
bovenaan. Draai het na render.py (dezelfde edit.py); het rendert twee keer, dus het duurt ongeveer zo lang als de
render zelf. Eline zet de map daarna via Google Drive voor desktop als `capcut` in de map van de reel (de .mov kan
een paar honderd MB zijn, te groot voor de Drive-koppeling).
"""
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS_ARG, PY, hf, load_edit, project_arg  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

# Alleen het beeld: alles in #root behalve de camera en het geluid weg, en in de camera alleen de video zelf. HyperFrames
# tekent elk videobeeld in een eigen element naast de video (id __render_frame_<id>__): dat van #v blijft staan.
VIDEO_CSS = """
#root > *:not(#foot):not(audio) { display:none !important; }
#cam > *:not(#v):not(#__render_frame_v__) { display:none !important; }
"""
# Alleen de lagen: de video en de ondertitels weg, de achtergrond doorzichtig. De uitsnede van de spreker blijft waar
# hij hoort (een haakje achter het hoofd): die valt precies over de video eronder.
LAGEN_CSS = """
html, body, #root, #foot, #cam { background:transparent !important; }
#v, #__render_frame_v__, #caps { display:none !important; }
"""


def variant(pub, naam, css, geluid):
    html = open(os.path.join(pub, "index.html"), encoding="utf-8").read()
    html = html.replace("</head>", f"<style>{css}</style>\n</head>", 1)
    if not geluid:
        html = re.sub(r'<audio id="mix"[^>]*></audio>', "", html)
    with open(os.path.join(pub, naam), "w", encoding="utf-8") as fh:
        fh.write(html)
    return naam


def srt_tijd(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def srt(project, uit):
    """korte regels: hoogstens 7 woorden of 32 tekens, een nieuwe regel na een pauze of aan het eind van een zin"""
    woorden = json.load(open(os.path.join(project, "words.json"), encoding="utf-8"))
    regels, nu = [], []
    for i, w in enumerate(woorden):
        nu.append(w)
        tekst = " ".join(x["text"] for x in nu)
        volgende = woorden[i + 1] if i + 1 < len(woorden) else None
        pauze = volgende and volgende["start"] - w["end"] > 0.35
        if not volgende or pauze or len(nu) >= 7 or len(tekst) >= 32 or w["text"].rstrip()[-1:] in ".?!":
            regels.append((nu[0]["start"], w["end"], tekst))
            nu = []
    with open(uit, "w", encoding="utf-8") as fh:
        for k, (a, b, t) in enumerate(regels, 1):
            fh.write(f"{k}\n{srt_tijd(a)} --> {srt_tijd(b)}\n{t}\n\n")
    return len(regels)


def main():
    project = project_arg()
    load_edit(project)
    pub = os.path.join(project, "public")
    uit = os.path.join(project, "studio", "capcut")
    os.makedirs(uit, exist_ok=True)
    n = srt(project, os.path.join(uit, "ondertitels.srt"))
    print(f"ondertitels.srt: {n} regels")
    if "--alleen-srt" in sys.argv:
        return
    for f in ("clean.mp4", "master.wav"):
        if not os.path.exists(os.path.join(pub, f)):
            sys.exit(f"public/{f} ontbreekt: draai eerst render.py")
    subprocess.run([PY, os.path.join(HERE, "build.py"), project], check=True)
    werk = os.path.join(project, "work", "capcut")
    os.makedirs(werk, exist_ok=True)
    try:
        # 1. de video: zelfde kwaliteit als de render, het geluid daarna precies uit master.wav (zoals render.py)
        c = variant(pub, "capcut-video.html", VIDEO_CSS, geluid=True)
        hf(["render", "-c", c, "-q", "delivery", "--crf", "15", "--fps", FPS_ARG, "--video-frame-format", "png",
            "--sdr", "--quiet", "-o", os.path.join("..", "work", "capcut", "video.mp4")], pub)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(werk, "video.mp4"), "-i",
                        os.path.join(pub, "master.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "320k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                        os.path.join(uit, "video.mp4")], check=True)
        # 2. de lagen: doorzichtig, zonder geluid (ProRes 4444 bewaart de doorzichtigheid; CapCut leest het)
        c = variant(pub, "capcut-lagen.html", LAGEN_CSS, geluid=False)
        hf(["render", "-c", c, "--format", "mov", "--fps", FPS_ARG, "--sdr", "--quiet",
            "-o", os.path.join("..", "studio", "capcut", "effecten.mov")], pub)
    finally:
        for f in ("capcut-video.html", "capcut-lagen.html"):
            if os.path.exists(os.path.join(pub, f)):
                os.remove(os.path.join(pub, f))
        shutil.rmtree(os.path.join(pub, "snapshots"), ignore_errors=True)
    for f in sorted(os.listdir(uit)):
        print(f"{f}: {os.path.getsize(os.path.join(uit, f)) / 1e6:.1f} MB")
    print(f"klaar: {uit}")


if __name__ == "__main__":
    main()
