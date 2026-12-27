"""Shared helpers for the reel pipeline.

Every script takes the project folder as its first argument (for example ~/eline/projects/<slug>) and reads that
project's edit.py: the one file that describes a video (source clip, keep ranges, shots, captions, cards,
behind-head moments, camera, sound). Kit files (fonts, css, sfx, card library) come from this repo.
"""
import builtins
import importlib.util
import json
import os
import subprocess
import sys

# Eline: text files are UTF-8 on every computer. Windows opens text in its own code page by default, which breaks
# on Dutch words (e, accents) and quotes in words.json, edit.py and the storyboard. Child processes get UTF-8 mode.
_open = builtins.open


def _utf8_open(file, mode="r", buffering=-1, encoding=None, *args, **kw):
    if "b" not in mode and encoding is None:
        encoding = "utf-8"
    return _open(file, mode, buffering, encoding, *args, **kw)


builtins.open = _utf8_open
_symlink = os.symlink


def _link_or_copy(src, dst, *a, **kw):                    # Eline: Windows staat symlinks vaak niet toe
    try:
        return _symlink(src, dst, *a, **kw)
    except OSError:
        import shutil
        real = src if os.path.isabs(src) else os.path.join(os.path.dirname(dst), src)
        if os.path.isdir(real):
            shutil.copytree(real, dst, dirs_exist_ok=True)
        else:
            try:
                os.link(real, dst)
            except OSError:
                shutil.copy2(real, dst)


os.symlink = _link_or_copy
_sp_run = subprocess.run


def _utf8_run(*a, **kw):                                  # Eline: Windows leest uitvoer anders als cp1252
    if (kw.get("text") or kw.get("universal_newlines")) and "encoding" not in kw:
        kw["encoding"] = "utf-8"
        kw.setdefault("errors", "replace")
    return _sp_run(*a, **kw)


subprocess.run = _utf8_run
os.environ.setdefault("PYTHONUTF8", "1")
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except (AttributeError, OSError):
    pass

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # this repo
HOME = os.path.expanduser(os.environ.get("ELINE_HOME", "~/eline"))  # the creator's style, projects, the kit's tools
BIN = os.path.join(HOME, "tools", "bin")                  # ffmpeg, ffprobe and Node that setup fetched, when it had to
if os.path.isdir(BIN):
    os.environ["PATH"] = BIN + os.pathsep + os.environ.get("PATH", "")   # every subprocess below finds them first
try:
    VERSION = open(os.path.join(KIT, "VERSION")).read().strip()                 # the kit release (VERSION file)
except OSError:
    VERSION = "unknown"


def _venv_py(root):
    return os.path.join(root, ".venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(root, ".venv", "bin", "python")


# setup.py installs into HOME (the skill folder can be read-only); a .venv / vendor inside the kit is a dev fallback
PY = next((p for p in (_venv_py(HOME), _venv_py(KIT)) if os.path.exists(p)), _venv_py(HOME))
VENDOR = next((d for d in (os.path.join(HOME, "vendor"), os.path.join(KIT, "kit", "vendor"))
               if os.path.exists(os.path.join(d, "gsap.min.js"))), os.path.join(HOME, "vendor"))
MODELS = os.path.join(HOME, "models")
_BROWSER = os.path.join(HOME, "vendor", "browser-path.txt")      # setup picked a render browser (Linux on ARM)
if os.path.exists(_BROWSER) and not os.environ.get("HYPERFRAMES_BROWSER_PATH"):
    _b = open(_BROWSER).read().strip()
    if os.path.exists(_b):
        os.environ["HYPERFRAMES_BROWSER_PATH"] = _b              # every HyperFrames call below inherits it
HF = ["npx.cmd" if os.name == "nt" else "npx", "-y", "hyperframes@0.8.139"]                               # pinned: every reel renders the same way

# Eline: het ritme van de opname blijft. Een telefoon filmt 24, 25, 30, 50 of 60 beelden per seconde (of de NTSC-
# varianten 29,97 en 59,94); de reel krijgt hetzelfde ritme, niet altijd 30. Boven 60 (slow motion) wordt het 60,
# want Instagram speelt niet meer af. Per project vastgelegd in work/fps.json, zodat elk script hetzelfde ritme ziet.
RATES = [(24000, 1001), (24, 1), (25, 1), (30000, 1001), (30, 1), (50, 1), (60000, 1001), (60, 1)]


def _probe_rate(src):
    """het echte ritme van een opname: gemiddeld beelden per seconde (r_frame_rate liegt bij telefoons met VFR)"""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=avg_frame_rate,r_frame_rate,nb_frames,duration", "-of", "json", src],
                             capture_output=True, text=True, timeout=60).stdout
        st = json.loads(out)["streams"][0]
        num, den = (int(x) for x in (st.get("avg_frame_rate") or "0/0").split("/"))
        if not num or not den:
            num, den = (int(x) for x in st["r_frame_rate"].split("/"))
        return num / den
    except Exception:
        return 30.0


def snap_rate(fps):
    """het dichtstbijzijnde standaardritme, als (teller, noemer); boven 60 wordt het 60"""
    fps = min(float(fps or 30), 60.0)
    return min(RATES, key=lambda r: abs(r[0] / r[1] - fps))


def _project_rate():
    """het ritme van het project in sys.argv[1]: work/fps.json, anders FPS in edit.py, anders gemeten aan SRC"""
    import re
    proj = os.path.abspath(os.path.expanduser(sys.argv[1])) if len(sys.argv) > 1 else ""
    ed = os.path.join(proj, "edit.py")
    if not proj or not os.path.isfile(ed):
        return (30, 1)
    cache = os.path.join(proj, "work", "fps.json")
    text = open(ed, encoding="utf-8").read()
    src = re.search(r'^SRC\s*=\s*[rRuU]?["\'](.+?)["\']', text, re.M)
    src = os.path.expanduser(src.group(1)) if src else ""
    fixed = re.search(r'^FPS\s*=\s*\(?\s*(\d+)\s*(?:,\s*(\d+))?', text, re.M)        # FPS = 25 of FPS = (30000, 1001)
    if fixed:
        return (int(fixed.group(1)), int(fixed.group(2) or 1))
    if os.path.exists(cache):
        d = json.load(open(cache, encoding="utf-8"))
        if d.get("src") == src:
            return tuple(d["rate"])
    rate = snap_rate(_probe_rate(src)) if src and os.path.exists(src) else (30, 1)
    if src and os.path.exists(src):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        json.dump({"src": src, "rate": list(rate), "gemeten": round(_probe_rate(src), 3)}, open(cache, "w", encoding="utf-8"))
    return rate


RATE = _project_rate()
FPS = RATE[0] / RATE[1]
FPS_ARG = f"{RATE[0]}/{RATE[1]}" if RATE[1] != 1 else str(RATE[0])     # voor HyperFrames en ffmpeg (-r)

# Eline: de veilige randen van een staande reel (1080x1920). Instagram legt bovenin de kop en onderin de caption,
# de knoppen en de naam over het beeld. Geen tekst in de bovenste 250 px en de onderste 420 px.
SAFE_TOP, SAFE_BOTTOM = 250, 420


def woordenlijst():
    """de woordenlijst van de gebruiker: HOME/style/woordenlijst.txt. Per regel een naam of vakwoord (gaat naar Whisper
    als hint), of 'verhoord = goed' (vervangt een woord dat Whisper verkeerd hoort). # is commentaar.
    Geeft (hints, fixes)."""
    path = os.path.join(HOME, "style", "woordenlijst.txt")
    hints, fixes = [], {}
    if not os.path.exists(path):
        return hints, fixes
    for line in open(path, encoding="utf-8"):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        if "=" in line:
            fout, goed = (x.strip() for x in line.split("=", 1))
            if fout and goed:
                fixes[fout.lower()] = goed
                if goed not in hints:
                    hints.append(goed)
        elif line not in hints:
            hints.append(line)
    return hints, fixes


def fix_word(token, fixes):
    """een woord uit Whisper verbeteren met FIXES, hoofdletterongevoelig, met de leestekens eromheen behouden"""
    if not fixes:
        return token
    if token in fixes:
        return fixes[token]
    low = {k.lower(): v for k, v in fixes.items()}
    lead = len(token) - len(token.lstrip("\"'([¿¡"))
    trail = len(token) - len(token.rstrip(".,!?;:\"')]…"))
    core = token[lead:len(token) - trail] if trail else token[lead:]
    if core.lower() in low:
        return token[:lead] + low[core.lower()] + (token[len(token) - trail:] if trail else "")
    return token


def probe_color(src):
    """kleurgegevens van de opname: (transfer, primaries). HDR van een telefoon is 'arib-std-b67' (HLG, iPhone en
    Android) of 'smpte2084' (PQ, HDR10)."""
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=color_transfer,color_primaries", "-of", "json", src],
                             capture_output=True, text=True, timeout=60).stdout
        st = json.loads(out)["streams"][0]
        return st.get("color_transfer", ""), st.get("color_primaries", "")
    except Exception:
        return "", ""


def is_hdr(src):
    return probe_color(src)[0] in ("arib-std-b67", "smpte2084")


def to_sdr_filter(src):
    """het filter dat HDR van de telefoon omzet naar gewone kleuren (BT.709), zonder grauw of overbelicht beeld:
    eerst naar lineair licht, dan de lichtste delen zacht afronden (tonemap mobius, behoudt huidtinten), dan BT.709.
    Getest 16 dec 2026 op een HLG-clip: npl 100 met mobius 0.3 komt het dichtst bij het origineel (SSIM 0,98, even
    helder en verzadigd); npl 203 of hable maakt het beeld te donker.
    Lege string als de opname al gewoon (SDR) is."""
    if not is_hdr(src):
        return ""
    return ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=mobius:param=0.3:desat=0,"
            "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")


def q(t):
    """snap a time to its frame"""
    return round(t * FPS) / FPS


def clip_start(t):
    """a clip's data-start for the frame that holds t: 2ms early so the renderer never shows it a frame late (never
    before 0: a negative data-start fails the check)"""
    return max(0.0, q(t) - 0.002)


def project_arg():
    if len(sys.argv) < 2 or not os.path.isdir(os.path.expanduser(sys.argv[1])):
        sys.exit(f"usage: {os.path.basename(sys.argv[0])} <project folder> [options]")
    return os.path.abspath(os.path.expanduser(sys.argv[1]))


def load_edit(project):
    """import <project>/edit.py as a module, with PROJECT set and kit defaults filled in"""
    path = os.path.join(project, "edit.py")
    spec = importlib.util.spec_from_file_location("edit", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.PROJECT = project
    m.MODE = pack_mode(project, getattr(m, "STYLE", "hifi"))
    if not hasattr(m, "J_LEAD") and "j_lead" in m.MODE:
        m.J_LEAD = m.MODE["j_lead"]
    for k, v in DEFAULTS.items():
        if not hasattr(m, k):
            setattr(m, k, v)
    if m.CAM_ORIGIN is None:
        m.CAM_ORIGIN = (540, 760) if m.CANVAS[0] < m.CANVAS[1] else (m.CANVAS[0] // 2, 400)
    return m


def pack_mode(project, mode):
    """the creator's settings for this mode, from the pack the project was made with (else their current pack)"""
    import style as ST
    local = os.path.join(project, "style", "style.json")
    return dict(ST.load(local if os.path.exists(local) else None).get("modes", {}).get(mode, {}))


def wide(E):
    return E.CANVAS[0] > E.CANVAS[1]


DEFAULTS = dict(
    J_LEAD=0.30,          # J-cut: the next line's audio leads its picture by this much
    HOLD=1.30,            # picture keeps running after the last word (end hold / end card)
    J_LEADS=None,         # Eline: per knip de J-cut (knip.py zet ze, korter dan de marge voor het volgende woord)
    TEMPO=None,           # Eline: rustig, normaal of snel; leeg = de reelstijl (style.json "tempo")
    FIXES={},             # whisper mishearings -> the real word
    PROMPT="",            # whisper prompt with the names and terms in the script
    HOOK=None,
    BEHIND=[],
    CUT_WINDOWS=[],
    BW=[],
    CAMERA={},
    END_CARD=None,        # opt-in only
    CARD_SFX=[],
    FX=[],                # hand-built motion graphics: [dict(id, layer, at, end, note)], files in <project>/fx/<id>/
    TITLE="Reel",
    CANVAS=(1080, 1920),  # output size: (1080, 1920) the 9:16 reel; (1920, 1080) the 16:9 wide cut of the same edit
    CAM_ORIGIN=None,      # where the camera scales from (px); default (540, 760), (960, 400) on a wide canvas
    GRADES=[],            # [(start, end, "warm"|"moody"|css filter)]: looks the script asks for, over the house grade
    NEEDS=[],             # storyboard: [(beat id, what the creator should send)], assets the edit is waiting on
    GENERATED=[],         # storyboard: [(beat id, what a connected generator made, which model)], tagged so they can cut it
)


BROWSER_BLOCKED = ("MachPortRendezvousServer",)                   # a macOS sandbox (Codex) refusing the browser


def hf(args, cwd):
    """run the pinned HyperFrames CLI in cwd. On failure print the end of its output and the fix, then stop: a
    sandbox that blocks the headless browser (Codex's default on macOS) gets told exactly that"""
    r = subprocess.run(HF + list(args), cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        out = r.stdout + r.stderr
        print(out[-2500:], file=sys.stderr)
        again = f"  cd \"{cwd}\" && {' '.join(HF + list(args))}"
        if any(s in out for s in BROWSER_BLOCKED) or (os.environ.get("CODEX_SANDBOX") and "Failed to launch the browser" in out):
            sys.exit("The render browser can't start here: this agent's sandbox blocks headless Chrome. Give the "
                     "session full access (Codex: Full access, or `codex --sandbox danger-full-access`) or run this "
                     f"outside the sandbox:\n{again}")
        if "Failed to launch the browser" in out:
            sys.exit("The render browser failed to start (its error is above). Run `python3 setup/setup.py`: it tests "
                     f"the browser and installs one that works on this computer. Then rerun:\n{again}")
        sys.exit(f"hyperframes {args[0]} failed. Rerun it to see everything:\n{again}")
    return r


def timeline(project):
    return json.load(open(os.path.join(project, "timeline.json")))


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)
