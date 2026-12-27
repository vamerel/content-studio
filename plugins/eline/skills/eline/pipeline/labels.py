"""Eline: de video's van de gebruiker bekijken en meten, voor de labels in de Bibliotheek video's.

Eline draait dit aan het begin van elke sessie. Het kijkt in de Contentinbox (wat er nieuw is) en in de Bibliotheek
video's (wat nog geen label van Eline heeft), via Google Drive voor desktop. Per video:
  - de duur, staand of liggend, het ritme (fps) en of het HDR is;
  - vier beelden op een vel (labels/<naam>.jpg): daar kijkt Eline naar voor "wat je ziet" en de soort;
  - wat er gezegd wordt (Whisper small, de woordenlijst van de gebruiker erbij) en hoeveel van de tijd er gesproken wordt;
  - hoeveel harde beeldwissels er per minuut zijn en of de telefoon er zijn gegevens in liet staan: samen een
    hint of de video al bewerkt is (een montage uit een app);
  - dubbele bestanden (precies hetzelfde bestand onder twee namen).
Het schrijft labels/<naam>.json en, als er gesproken wordt, labels/<naam>.txt met het transcript. Wat al gemeten is
(zelfde grootte en datum) slaat het over. Het verandert niets in Drive: hernoemen, beschrijven en verplaatsen doet
Eline daarna zelf met de Google Drive-koppeling, en het transcript zet ze in de map Transcripten (zie SKILL.md).

Daarna, als Eline per video de labels heeft bepaald:
  PY pipeline/labels.py --schrijf <beslissingen.json>
met een lijst [{"oud": "<bestandsnaam nu>", "naam": "<nieuwe naam met extensie>", "soort": "...", "bewerkt": "nee",
"wat": "...", "onderwerp": "...", "past_bij": ["..."]}]. Dat hernoemt elke video via Drive voor desktop, zet hem in
de Bibliotheek video's (een video uit de Contentinbox), zet het transcript in Transcripten/<naam>.txt en schrijft alle
labels in labels.json in de bibliotheek. De Drive-koppeling mag een video die de gebruiker zelf uploadde niet
hernoemen of beschrijven; Drive voor desktop wel, en Drive houdt hetzelfde bestand (dezelfde id).

Run: PY pipeline/labels.py [--map <map>] [--alles] [--geen-spraak]
  --map   een andere map dan de Contentinbox en de Bibliotheek video's (bijvoorbeeld om te testen)
  --alles ook video's die al een label hebben opnieuw meten
"""
import hashlib
import json
import os
import string
import subprocess
import sys

sys.argv = [sys.argv[0], "--"] + sys.argv[1:]        # common.py leest argv[1] als project; dit script heeft er geen
from common import HOME, woordenlijst, is_hdr      # noqa: E402
sys.argv = [sys.argv[0]] + sys.argv[2:]

VIDEO = (".mp4", ".mov", ".m4v", ".webm", ".3gp")
OUT = os.path.join(HOME, "labels")
INBOX_NAMEN = ("1. Contentinbox", "Contentinbox")
BIB_NAMEN = ("3. Bibliotheek video's", "Bibliotheek video's")


def drive_root():
    """De map Content Studio in Google Drive voor desktop: ELINE_DRIVE, of zoeken op elke schijfletter."""
    eigen = os.environ.get("ELINE_DRIVE")
    if eigen and os.path.isdir(eigen):
        return eigen
    kandidaten = []
    if os.name == "nt":
        for l in string.ascii_uppercase:
            for mijn in ("Mijn Drive", "My Drive", "Meine Ablage"):
                kandidaten.append(f"{l}:/{mijn}/Content Studio")
    else:
        base = os.path.expanduser("~/Library/CloudStorage")
        if os.path.isdir(base):
            for d in os.listdir(base):
                if d.startswith("GoogleDrive"):
                    for mijn in ("Mijn Drive", "My Drive"):
                        kandidaten.append(os.path.join(base, d, mijn, "Content Studio"))
    return next((k for k in kandidaten if os.path.isdir(k)), None)


def submap(root, namen):
    return next((os.path.join(root, n) for n in namen if os.path.isdir(os.path.join(root, n))), None)


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return json.loads(r.stdout or "{}")


def maat(info):
    v = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    w, h = int(v.get("width", 0)), int(v.get("height", 0))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = abs(int(float(sd["rotation"]))) % 180
    rot = rot or abs(int(float((v.get("tags") or {}).get("rotate", 0)))) % 180
    if rot == 90:
        w, h = h, w
    fmt = "vierkant" if w and abs(w - h) / max(w, h) < 0.06 else ("staand" if h > w else "liggend")
    try:
        a, b = v.get("avg_frame_rate", "0/1").split("/")
        fps = round(float(a) / float(b), 2) if float(b) else 0
    except (ValueError, ZeroDivisionError):
        fps = 0
    return w, h, fmt, fps, v


def telefoon_gegevens(info):
    """Liet de telefoon zijn eigen gegevens in het bestand? Een export uit een montage-app doet dat meestal niet."""
    tags = {k.lower(): str(v) for k, v in (info.get("format", {}).get("tags") or {}).items()}
    for s in info.get("streams", []):
        tags.update({k.lower(): str(v) for k, v in (s.get("tags") or {}).items()})
    tel = any(k.startswith(("com.android.", "com.apple.quicktime.make", "com.apple.quicktime.model")) for k in tags)
    tel = tel or any(x in tags.get("handler_name", "").lower() for x in ("videohandle", "core media")) and "location" in " ".join(tags)
    app = next((n for n in ("capcut", "inshot", "vn ", "splice", "imovie", "premiere", "davinci", "canva", "edits")
                if n in " ".join(tags.values()).lower()), "")
    return tel, app.strip(), tags


def wissels(path, dur):
    """Harde beeldwissels per minuut (scene > 0.35), op een klein beeld."""
    if dur <= 0:
        return 0.0
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an", "-vf",
                        "scale=160:-2,select='gt(scene,0.35)',showinfo", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    n = r.stderr.count("pts_time:")
    return round(n / (dur / 60.0), 1)


def vel(path, dur, uit):
    """Vier beelden naast elkaar, 270 breed, voor Eline om naar te kijken."""
    ins, filt = [], []
    for i, f in enumerate((0.1, 0.35, 0.6, 0.85)):
        ins += ["-ss", f"{max(0, dur * f):.2f}", "-i", path]
        filt.append(f"[{i}:v]scale=270:270:force_original_aspect_ratio=decrease,pad=270:270:(ow-iw)/2:(oh-ih)/2:white,setsar=1[v{i}]")
    filt.append("[v0][v1][v2][v3]hstack=4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(filt), "-frames:v", "1", "-q:v", "4", uit],
                   check=False)


def vingerafdruk(path):
    h = hashlib.md5()
    with open(path, "rb") as fh:
        h.update(fh.read(4 << 20))
    return f"{os.path.getsize(path)}-{h.hexdigest()[:12]}"


_MODEL = None


def spraak(path, dur):
    """Wat er gezegd wordt (Whisper small; snel genoeg voor een label, Eline gebruikt medium bij het bewerken)."""
    global _MODEL
    import numpy as np
    from scipy.io import wavfile
    wav = os.path.join(OUT, "_spraak.wav")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "16000", wav], capture_output=True)
    if r.returncode or not os.path.exists(wav):
        return "", 0.0                               # geen geluidsspoor
    sr, pcm = wavfile.read(wav)
    if not len(pcm) or np.abs(pcm).max() < 300:
        return "", 0.0                               # stil
    if _MODEL is None:
        from faster_whisper import WhisperModel
        _MODEL = WhisperModel("small", compute_type="int8")
    hints, fixes = woordenlijst()
    from common import fix_word
    segs, info = _MODEL.transcribe(pcm.astype(np.float32) / 32768.0, language="nl", vad_filter=True,
                                   initial_prompt=", ".join(hints) or None, condition_on_previous_text=False)
    tekst, spreek = [], 0.0
    for s in segs:
        if s.no_speech_prob > 0.6 or s.avg_logprob < -1.2:
            continue                                 # muziek of geruis, geen woorden
        spreek += s.end - s.start
        tekst.append(" ".join(fix_word(w, fixes) for w in s.text.strip().split()))
    return " ".join(tekst).strip(), round(min(1.0, spreek / dur), 2) if dur else 0.0


def meet(path, map_soort, geen_spraak):
    info = probe(path)
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    w, h, fmt, fps, v = maat(info)
    tel, app, _ = telefoon_gegevens(info)
    stem = os.path.splitext(os.path.basename(path))[0]
    uit = os.path.join(OUT, stem)
    vel(path, dur, uit + ".jpg")
    tekst, aandeel = ("", 0.0) if geen_spraak else spraak(path, dur)
    if tekst:
        open(uit + ".txt", "w", encoding="utf-8").write(tekst + "\n")
    wpm = wissels(path, dur)
    bewerkt = bool(app) or (not tel and wpm >= 6)
    soort = "talking head" if aandeel >= 0.45 else ("b-roll" if aandeel < 0.15 else "talking head of b-roll")
    return {
        "bestand": os.path.basename(path), "pad": path, "map": map_soort,
        "duur": round(dur, 1), "breed": w, "hoog": h, "formaat": fmt, "fps": fps, "hdr": is_hdr(path),
        "spraak": aandeel, "transcript": (uit + ".txt") if tekst else "", "woorden": len(tekst.split()),
        "wissels_per_minuut": wpm, "telefoongegevens": tel, "app": app,
        "hint_bewerkt": bewerkt, "hint_soort": soort, "vel": uit + ".jpg",
        "vingerafdruk": vingerafdruk(path), "grootte": os.path.getsize(path), "gewijzigd": int(os.path.getmtime(path)),
    }


def heeft_label(path):
    """Staat de video in labels.json van de bibliotheek? Dan heeft hij een label van Eline."""
    idx = os.path.join(os.path.dirname(path), "labels.json")
    if not os.path.exists(idx):
        return False
    return os.path.basename(path) in json.load(open(idx, encoding="utf-8")).get("videos", {})


def tijd(s):
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


def schrijf(pad_beslissingen):
    """Hernoemen, verplaatsen, transcript en labels.json, uit de beslissingen van Eline."""
    import datetime
    import shutil
    root = drive_root()
    if not root:
        sys.exit("Ik vind je map Content Studio in Google Drive voor desktop niet.")
    bib = submap(root, BIB_NAMEN) or os.path.join(root, BIB_NAMEN[0])
    os.makedirs(bib, exist_ok=True)
    tr = os.path.join(bib, "Transcripten")
    index_pad = os.path.join(bib, "labels.json")
    index = json.load(open(index_pad, encoding="utf-8")) if os.path.exists(index_pad) else {"versie": 1, "videos": {}}
    vandaag = datetime.date.today().isoformat()
    for b in json.load(open(pad_beslissingen, encoding="utf-8")):
        stem = os.path.splitext(b["oud"])[0]
        meting = json.load(open(os.path.join(OUT, stem + ".json"), encoding="utf-8"))
        bron = meting["pad"]
        if not os.path.exists(bron):
            print(f"niet gevonden: {bron}")
            continue
        naam = b["naam"]
        doel = os.path.join(bib, naam)
        if os.path.exists(doel) and os.path.abspath(doel) != os.path.abspath(bron):
            sys.exit(f"{naam} bestaat al in de bibliotheek: kies een ander nummer")
        if os.path.abspath(doel) != os.path.abspath(bron):
            shutil.move(bron, doel)                      # Drive voor desktop: zelfde bestand, nieuwe naam of map
        heeft_tekst = bool(meting.get("transcript")) and os.path.exists(meting["transcript"]) and b.get("transcript", True)
        if heeft_tekst:
            os.makedirs(tr, exist_ok=True)
            shutil.copy(meting["transcript"], os.path.join(tr, os.path.splitext(naam)[0] + ".txt"))
        index["videos"].pop(b["oud"], None)
        index["videos"][naam] = {
            "soort": b["soort"], "bewerkt": b.get("bewerkt", "nee"), "wat": b["wat"],
            "onderwerp": b.get("onderwerp", ""), "duur": tijd(meting["duur"]), "seconden": meting["duur"],
            "formaat": meting["formaat"], "transcript": ("Transcripten/" + os.path.splitext(naam)[0] + ".txt") if heeft_tekst else "",
            "past_bij": b.get("past_bij", []), "gelabeld": vandaag,
        }
        meting.update(gelabeld=vandaag, naam=naam, pad=doel, map="bibliotheek")
        json.dump(meting, open(os.path.join(OUT, stem + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"{b['oud']} -> {naam}")
    index["bijgewerkt"] = vandaag
    with open(index_pad, "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, indent=1)
    print(f"labels.json: {len(index['videos'])} video's")


def main():
    args = sys.argv[1:]
    os.makedirs(OUT, exist_ok=True)
    if "--schrijf" in args:
        return schrijf(args[args.index("--schrijf") + 1])
    if "--map" in args:
        mappen = [("map", args[args.index("--map") + 1])]
    else:
        root = drive_root()
        if not root:
            sys.exit("Ik vind je map Content Studio in Google Drive voor desktop niet. Installeer Google Drive voor desktop "
                     "en log in, of zet het pad in ELINE_DRIVE.")
        mappen = [("contentinbox", submap(root, INBOX_NAMEN)), ("bibliotheek", submap(root, BIB_NAMEN))]
    alles, geen_spraak = "--alles" in args, "--geen-spraak" in args
    rijen, vingers = [], {}
    for soort, m in mappen:
        if not m:
            continue
        for n in sorted(os.listdir(m)):                       # alleen direct in de map, geen submappen
            p = os.path.join(m, n)
            if not (os.path.isfile(p) and n.lower().endswith(VIDEO)):
                continue
            stem = os.path.splitext(n)[0]
            j = os.path.join(OUT, stem + ".json")
            oud = json.load(open(j, encoding="utf-8")) if os.path.exists(j) else None
            if oud and oud.get("grootte") == os.path.getsize(p) and oud.get("gewijzigd") == int(os.path.getmtime(p)) and not alles:
                r = oud
                r.update(pad=p, map=soort)
            elif soort == "bibliotheek" and heeft_label(p) and not alles:
                continue
            else:
                print(f"meten: {n} ...", flush=True)
                r = meet(p, soort, geen_spraak)
                if oud and oud.get("gelabeld"):
                    r["gelabeld"] = oud["gelabeld"]
            json.dump(r, open(j, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            r["dubbel_van"] = vingers.get(r["vingerafdruk"], "")
            vingers.setdefault(r["vingerafdruk"], n)
            rijen.append(r)
    if not rijen:
        print("Geen nieuwe video's zonder label.")
        return
    print(f"\n{len(rijen)} video's (vellen en transcripten in {OUT}):")
    for r in rijen:
        extra = f"  DUBBEL van {r['dubbel_van']}" if r["dubbel_van"] else ""
        print(f"  [{r['map']}] {r['bestand']}: {tijd(r['duur'])}, {r['formaat']}, {r['fps']} fps"
              f"{', HDR' if r['hdr'] else ''}, spraak {int(r['spraak'] * 100)}% ({r['woorden']} woorden), "
              f"{r['wissels_per_minuut']} wissels/min, {'telefoon' if r['telefoongegevens'] else 'geen telefoongegevens'}"
              f"{', app ' + r['app'] if r['app'] else ''} -> {r['hint_soort']}{', waarschijnlijk al bewerkt' if r['hint_bewerkt'] else ''}{extra}")
    json.dump(rijen, open(os.path.join(OUT, "laatste.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
