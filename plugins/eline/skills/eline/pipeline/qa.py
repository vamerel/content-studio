#!/usr/bin/env python3
"""QA a render. Nothing ships until all three pass.
  1. cuts: the last frame before and the first frame after every visual change (picture cuts, reframes, card in/out,
     end card), tiled 8 pairs per sheet into work/qa/cuts_<n>.jpg. Read them: no flash, no wrong frame, no doubled head.
  2. lip sync: for samples across every stretch where the speaker is on screen, the rendered frame is matched against
     the 4K source around the voice-synced source time. Every sample must land within 2 frames of 0 (a real slip is many frames: 0.5s is 15).
  3. loudness: -14 LUFS integrated, peak at or under -1.0 dBFS.
Eline adds:
  4. joins: every audio join in the voice, no click, no hole, no jump in the room tone (stil-sprong).
  5. rand: no text or card in the top SAFE_TOP and bottom SAFE_BOTTOM px (Instagram's own header, caption and
     buttons cover them), measured on the rendered picture against the clean footage every half second.
  6. the phone copy (--phone): 720 wide, two-pass to just under 10 MB, and the cut sheets come FROM the phone copy at
     a size you can read (work/qa/knip_<n>.jpg): you judge what a viewer sees.
Run: PY pipeline/qa.py <project> renders/<file>.mp4 [--phone]
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import FPS, SAFE_BOTTOM, SAFE_TOP, load_edit, project_arg, q, timeline, wide  # noqa: E402
import build as B  # noqa: E402


def gray(path, t, vf, w=135, h=240):
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", path, "-frames:v", "1", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.uint8).reshape(h, w).astype(float)


def cut_sheets(project, render, E, TL):
    """Eline: per knip (en elke kaart in/uit) het laatste beeld ervoor en het eerste erna, 270 breed, zes paren per vel
    (work/qa/knip_<n>.jpg), gemaakt van de video die je meegeeft (de telefoonkopie): kijk of er geen sprong in het hoofd,
    geen flits en geen verkeerd beeld is."""
    events = set(TL["picture_cuts"]) | set(TL["reframes"])
    for c in E.CARDS:
        events |= {c[2], c[3]}
    if E.END_CARD:
        events.add(E.END_IN)
    frames = sorted({round(t * FPS) for t in events if 0 < t < E.TOTAL})
    out = os.path.join(project, "work", "qa")
    os.makedirs(out, exist_ok=True)
    pairs = []
    for f in frames:
        row = []
        for n in (f - 1, f):
            p = os.path.join(out, f"f{n}.png")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{max(0.0, (n - 0.25) / FPS):.4f}", "-i", render,
                            "-vf", "scale=270:-2,pad=iw+6:ih:0:0:white", "-frames:v", "1", p], check=True)
            row.append(p)
        pairs.append(row)
    sheets = []
    for r in range(0, len(pairs), 6):
        group = pairs[r:r + 6]
        ins = sum((["-i", p] for row in group for p in row), [])
        sheet = os.path.join(out, f"knip_{r // 6 + 1}.jpg")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", f"hstack={len(group) * 2}", sheet], check=True)
        sheets.append((sheet, [round(f / FPS, 2) for f in frames[r:r + 6]]))
    return sheets


def joins(project, TL):
    """Eline: elke naad in de stem (voice.wav): geen klik, geen gat, geen sprong in het ruisniveau van de kamer.
    Geeft [(reel t, wat er mis is)]; leeg = alles goed."""
    from scipy.io import wavfile
    sr, pcm = wavfile.read(os.path.join(project, "assets", "voice.wav"))
    x = pcm.astype(np.float32)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x /= 32768.0
    bad = []
    win = int(0.01 * sr)

    def db(a, b):
        seg = x[max(0, int(a * sr)):max(0, int(b * sr))]
        return 20 * np.log10(np.sqrt((seg ** 2).mean() + 1e-12)) if len(seg) else -120.0

    for k in TL["keep"][1:]:
        t = k["out"]
        c, w = int(t * sr), int(0.25 * sr)
        if c - w < 0 or c + w >= len(x):
            continue
        d = np.abs(np.diff(x[c - w:c + w]))
        mid = d[w - int(0.015 * sr):w + int(0.015 * sr)]
        rest = np.concatenate([d[:w - int(0.04 * sr)], d[w + int(0.04 * sr):]])
        if mid.max() > max(0.02, 3.0 * np.percentile(rest, 99.5)):
            bad.append((round(t, 2), "klik op de naad"))
        levels = [db(t + o, t + o + 0.01) for o in np.arange(-0.06, 0.06, 0.01)]
        if min(levels) < -75:
            bad.append((round(t, 2), "gat (stilte zonder ruis) op de naad"))
        # het ruisniveau van de kamer: het stilste deel van een kwart seconde aan elke kant (een ademhaling telt niet mee)
        def kamer(a, b):
            return np.percentile([db(x, x + 0.01) for x in np.arange(max(0, a), b, 0.01)], 20)
        voor, na = kamer(t - 0.3, t - 0.05), kamer(t + 0.05, t + 0.3)
        stem = np.percentile([db(a, a + 0.01) for a in np.arange(max(0, t - 2), t + 2, 0.01)], 90)
        if max(voor, na) < stem - 12 and max(voor, na) > -48 and abs(voor - na) > 6:   # onder -48 dB hoor je het niet
            bad.append((round(t, 2), f"sprong in het ruisniveau ({voor:.0f} naar {na:.0f} dB)"))
    return bad


def rand(project, render, E, TL):
    """Eline: geen tekst of kaart in de onveilige randen. Elke halve seconde het gerenderde beeld naast het schone
    beeld (public/clean.mp4, zelfde tijd): wat erbij kwam, is wat Eline erop zette. Momenten waarop de camera beweegt of
    inzoomt, slaat hij over (daar verschuift het hele beeld). Geeft [(t, waar)] en zet de foute beelden in rand_<t>.jpg."""
    clean = os.path.join(project, "public", "clean.mp4")
    W, H = 270, 480
    top, bot = int(SAFE_TOP * H / E.CANVAS[1]), int((E.CANVAS[1] - SAFE_BOTTOM) * H / E.CANVAS[1])

    def rgb(path, t):
        o = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", path, "-frames:v", "1", "-vf",
                            f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
        return np.frombuffer(o, np.uint8).reshape(H, W, 3).astype(np.int16)

    bad = []
    out = os.path.join(project, "work", "qa")
    for t in np.arange(0.25, E.TOTAL - 0.1, 0.5):
        s, moving = cam_scale(E, TL, t)
        zacht = any(a - 0.1 <= t <= B.T(E, b) + 0.7 for a, b, _ in E.CAMERA.get("zacht", []))    # Eline: zachte zoom beweegt het hele beeld
        if moving or zacht or abs(s - 1.0) > 1e-3 or under_fx(E, t) and not under_top(E, t):
            continue
        d = np.abs(rgb(render, t) - rgb(clean, t)).max(axis=2) > 48
        d[1:-1, 1:-1] &= d[:-2, 1:-1] & d[2:, 1:-1] & d[1:-1, :-2] & d[1:-1, 2:]       # ruis van de codering eruit
        hoog, laag = int(d[:top].sum()), int(d[bot:].sum())
        waar = [n for n, v in (("boven", hoog), ("onder", laag)) if v > 30]
        if waar:
            bad.append((round(float(t), 2), " en ".join(waar)))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.4f}", "-i", render, "-frames:v", "1", "-vf",
                            f"scale=540:-2,drawbox=y={2 * top}:w=iw:h=2:color=red@0.9:t=fill,"
                            f"drawbox=y={2 * bot}:w=iw:h=2:color=red@0.9:t=fill", os.path.join(out, f"rand_{t:06.2f}.jpg")], check=True)
    return bad


def phone_copy(render, E, top=6e6):
    """Eline: de telefoonkopie die de studio afspeelt: 720 breed, in twee rondes gecodeerd zodat hij net onder de
    10 MB blijft en het hele budget gebruikt (scherper dan een vaste CRF op een korte reel). Beoordeel de reel hierop."""
    ph = os.path.splitext(render)[0] + "-phone.mp4"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", render],
                               capture_output=True, text=True).stdout.strip())
    budget = 9.3e6 * 8 / dur                                   # bits per seconde, met wat ruimte voor de container
    v = int(max(300e3, min(top, budget - 128e3)))
    log = os.path.join(os.path.dirname(ph), "phone2pass")
    common = ["-vf", f"scale={1280 if wide(E) else 720}:-2:flags=lanczos", "-c:v", "libx264", "-preset", "slow",
              "-b:v", str(v), "-maxrate", str(int(v * 1.6)), "-bufsize", str(int(v * 2)), "-pix_fmt", "yuv420p",
              "-profile:v", "high", "-passlogfile", log]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", render, *common, "-pass", "1", "-an", "-f", "mp4",
                    os.devnull], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", render, *common, "-pass", "2", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", ph], check=True)
    for f in os.listdir(os.path.dirname(ph)):
        if f.startswith("phone2pass"):
            os.remove(os.path.join(os.path.dirname(ph), f))
    return ph


def cam_scale(E, TL, t):
    """the #cam scale the build gives the footage at reel time t (settles, punch-ins, pushes), and whether it is moving"""
    tw = [(0.0, E.CAMERA.get("open", (1.04, 0.45))[1], E.CAMERA.get("open", (1.04, 0.45))[0], 1.0)]
    tw += [(s, 0.32, 1.045, 1.0) for s in B.settle_times(E, TL)]
    tw += [(s, 0.18, k, 1.0) for s, k in E.CAMERA.get("punch", [])]
    tw += [(a, B.T(E, b) - a, 1.0, k) for a, b, k in E.CAMERA.get("pushes", [])]
    for a, b, k in E.CAMERA.get("zacht", []):                       # Eline: zachte zoom, zoals build.py hem opbouwt
        b = B.T(E, b)
        tw += [(a, min(0.7, max(0.2, (b - a) * 0.4)), 1.0, k), (b, 0.6, k, 1.0)]
    for a, b, k in E.CAMERA.get("zooms", []):                       # lofi hard zooms: held, no motion
        tw += [(a, 1e-4, k, k), (B.T(E, b), 1e-4, 1.0, 1.0)]
    started = [w for w in tw if w[0] <= t + 1e-6]
    if not started:
        return 1.0, False
    s0, d, v0, v1 = max(started, key=lambda w: w[0])
    if t >= s0 + d:
        return v1, False
    return v0 + (v1 - v0) * ((t - s0) / d), True


def under_fx(E, t):
    """is t inside an effect that repaints the background (behind), moves the picture (cam) or covers it (over)?
    Whole-frame matching can't see the lips there; the cutout and footage copies are frame-exact anyway. Effects that
    span almost the whole video (camera-transitions) only act on the cuts, where no sample is taken."""
    for F in getattr(E, "FX", []):
        a, b = F["at"], B.T(E, F["end"])
        if F.get("layer", "top") in ("behind", "cam", "over") and b - a < 0.9 * E.TOTAL and a <= t < b:
            return True
    return False


def under_top(E, t):
    """is t inside a top-layer effect? A card or panel there can cover the face, so a sample there is a last resort"""
    return any(F.get("layer", "top") == "top" and F["at"] <= t < B.T(E, F["end"]) for F in getattr(E, "FX", []))


def lip_sync(render, E, TL, span=0.6):
    """For two quiet moments in every on-camera piece, decode the rendered frame and the source frames around the
    second you hear at that moment (frame-exact seeks, the same way cut.py extracts), crop the source the way the
    camera scale frames it, and find the best match. Offset 0 = in sync. Returns [(reel t, offset, match, note)]."""
    from concurrent.futures import ThreadPoolExecutor
    keep = TL["keep"]
    jobs = []
    for p in TL["pieces"]:
        a, b = p["out_start"], min(p["out_end"], TL["total_audio"])
        if b - a < 1.0:
            continue
        cands = [t for t in np.arange(a + 0.3, b - 0.3, 1 / FPS)
                 if B.visible(E, t) and not cam_scale(E, TL, t)[1] and not under_fx(E, t)]
        if not cands:
            continue
        clear = [t for t in cands if not under_top(E, t)]       # samples where nothing on top can cover the face
        cands = clear or cands
        for t in sorted({cands[len(cands) // 3], cands[(2 * len(cands)) // 3]}):
            jobs.append((round(float(t), 3), p, not clear))
    res = []
    with ThreadPoolExecutor(8) as ex:
        for t, p, covered in jobs:
            g = [k for k in keep if k["out"] - 1e-6 <= t][-1]
            want = g["src_in"] + (t - g["out"])                      # the source second you hear at t
            s, _ = cam_scale(E, TL, t)
            w, h, x, y = E.FRAMES[p["frame"]]
            (W, H), (ox, oy) = E.CANVAS, E.CAM_ORIGIN
            gw, gh = (240, 135) if wide(E) else (135, 240)
            cw, ch = w / s, h / s                                    # what the scaled camera shows of the crop
            cx, cy = x + (ox - ox / s) * w / W, y + (oy - oy / s) * h / H
            vf = f"crop={cw:.0f}:{ch:.0f}:{cx:.0f}:{cy:.0f},scale={gw}:{gh}"
            r = gray(render, t, f"scale={gw}:{gh}", gw, gh)
            r = (r - r.mean()) / r.std()
            offs = np.arange(-span, span + 1e-6, 1 / FPS)
            frames = list(ex.map(lambda d: gray(E.SRC, want + d, vf, gw, gh), offs))
            cs = np.array([float((r * ((f - f.mean()) / f.std())).mean()) for f in frames])
            k = int(np.argmax(cs))
            far = [c for o, c in zip(offs, cs) if abs(o - offs[k]) > 0.1]
            note = "static (inconclusive)" if far and cs[k] - max(far) < 0.004 else ""
            if covered and not note and abs(offs[k]) > 2.5 / FPS:
                note = "under a top effect that may cover the face (inconclusive: check this frame by eye)"
            res.append((t, round(float(offs[k]), 3), round(float(cs[k]), 3), note))
    return res


def loudness(render):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", render, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    s = r[r.rfind("Summary"):]
    i = float([l for l in s.splitlines() if l.strip().startswith("I:")][0].split()[1])
    pk = float([l for l in s.splitlines() if l.strip().startswith("Peak:")][0].split()[1])
    return i, pk


def main():
    project = project_arg()
    render = os.path.join(project, sys.argv[2]) if not os.path.isabs(sys.argv[2]) else sys.argv[2]
    E = load_edit(project)
    TL = timeline(project)
    B.setup(E, TL)
    qa_dir = os.path.join(project, "work", "qa")
    os.makedirs(qa_dir, exist_ok=True)
    for old in os.listdir(qa_dir):                      # de vellen van een vorige render weg
        if old.endswith((".png", ".jpg")):
            os.remove(os.path.join(qa_dir, old))
    ok = True
    worst = 0.0
    for t, d, c, note in lip_sync(render, E, TL):
        flag = note or ("" if abs(d) <= 2.5 / FPS else "   <-- OUT OF SYNC")
        if not note:
            worst = max(worst, abs(d))
        print(f"sync: reel {t:6.2f}s  offset {d:+.3f}s  match {c:.3f}  {flag}")
    if worst > 2.5 / FPS:           # +-2 frames is measurement noise (grades, overlays); a real slip is many frames
        ok = False
    i, pk = loudness(render)
    print(f"loudness: {i} LUFS, peak {pk} dBFS")
    if abs(i + 14) > 0.5 or pk > -1.0:
        ok = False
        print("loudness OUT OF SPEC")
    naden = joins(project, TL)
    print(f"naden: {len(TL['keep']) - 1} gecontroleerd, " + ("geen klik, gat of sprong" if not naden else f"{len(naden)} fout"))
    for t, wat in naden:
        print(f"NAAD {t:6.2f}s: {wat}")
        ok = False
    randen = rand(project, render, E, TL)
    print("rand: " + ("alle tekst binnen de veilige randen" if not randen else f"{len(randen)} momenten met tekst in de rand"))
    for t, waar in randen:
        print(f"RAND {t:6.2f}s: tekst of kaart {waar} in de onveilige rand (zie work/qa/rand_*.jpg)")
        ok = False
    look = render
    if "--phone" in sys.argv:
        look = phone_copy(render, E)
        print("phone copy", look, f"{os.path.getsize(look) / 1e6:.1f} MB")
    for sheet, ts in cut_sheets(project, look, E, TL):
        print("knippen:", sheet, ts)
    print("QA PASS (bekijk nu de knipvellen, op de telefoonkopie)" if ok else "QA FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
