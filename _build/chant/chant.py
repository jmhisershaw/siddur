"""Render a GregoBase chant (or a GABC file) to a staff image (PNG) and a melody (MP3).

usage: python3 chant.py <slug> <gregobase-id | path.gabc> [--title "..."]
outputs: out/<slug>.png, out/<slug>.mp3, out/source/<slug>.gabc
"""
import os, re, sys, subprocess, pickle, shutil, tempfile
import mido
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SF2 = "/usr/share/sounds/sf2/default-GM.sf2"
UNIT = 0.36          # seconds per punctum
PROGRAM = 52         # GM "Choir Aahs" (0-based)


def load_gabc(src):
    if src.endswith(".gabc"):
        t = open(src, encoding="utf-8").read()
        import re as _re
        m = _re.search(r"^mode:\s*([^;]+);", t, _re.M)
        return (t.split("%%", 1)[1] if "%%" in t else t), ({"mode": m.group(1), "url": None} if m else {})
    C = pickle.load(open(os.path.join(HERE, "gb", "chants.pkl"), "rb"))
    c = C[int(src)]
    assert not c["copyrighted"], "copyrighted entry"
    body = "\n".join(e["content"] for e in c["gabc"]["elements"] if e["type"] == "gabc")
    return body, c


# ---------------------------------------------------------------- image
TEX = r"""\documentclass[12pt]{article}
\usepackage[paperwidth=17cm,paperheight=80cm,margin=0.4cm]{geometry}
\usepackage{fontspec}
\setmainfont{TeX Gyre Pagella}
\usepackage{gregoriotex}
\pagestyle{empty}
\begin{document}
\gresetinitiallines{1}
\grechangestaffsize{19}
\gregorioscore[a]{score}
\end{document}
"""


def render_png(gabc_body, mode, png_path):
    d = tempfile.mkdtemp()
    hdr = "name: x;\n" + (f"mode: {mode};\n" if mode else "") + "%%\n"
    open(os.path.join(d, "score.gabc"), "w", encoding="utf-8").write(hdr + gabc_body)
    open(os.path.join(d, "doc.tex"), "w").write(TEX)
    r = subprocess.run(["lualatex", "-interaction=nonstopmode", "-shell-escape", "doc.tex"],
                       cwd=d, capture_output=True, text=True, timeout=300)
    pdf = os.path.join(d, "doc.pdf")
    if not os.path.exists(pdf):
        print(r.stdout[-3000:]); raise SystemExit("lualatex failed")
    subprocess.run(["pdftocairo", "-png", "-r", "220", "-singlefile", "doc.pdf", "page"], cwd=d, check=True)
    im = Image.open(os.path.join(d, "page.png")).convert("RGB")
    bbox = ImageOps.invert(im).getbbox()
    pad = 24
    im = im.crop((max(bbox[0] - pad, 0), max(bbox[1] - pad, 0),
                  min(bbox[2] + pad, im.width), min(bbox[3] + pad, im.height)))
    im.save(png_path)
    shutil.rmtree(d)


# ---------------------------------------------------------------- melody
LET = "abcdefghijklm"
SCALE = [0, 2, 4, 5, 7, 9, 11]
BARS = {",": 0.6, "`": 0.6, ";": 1.2, ":": 1.8, "::": 2.6}


def parse(gabc_body):
    """Return list of (pitch_or_None, units). Pitch is semitones relative to 'do'."""
    body = re.sub(r"<[^>]*>", "", gabc_body)
    groups = re.findall(r"\(([^)]*)\)", body)
    do = LET.index("j")
    flats = set()
    ev = []

    def pitch(letter):
        idx = LET.index(letter.lower())
        deg = idx - do
        p = 12 * (deg // 7) + SCALE[deg % 7]
        if letter.lower() in flats:
            p -= 1
        return p

    for g in groups:
        g = re.sub(r"\[[^\]]*\]", "", g).strip()
        if not g:
            continue
        m = re.fullmatch(r"(c|f)b?([1-4])", g)
        if m:
            line = "dfhj"[int(m.group(2)) - 1]
            do = LET.index(line) - (0 if m.group(1) == "c" else 3)
            flats.clear()
            continue
        b = re.fullmatch(r"(::|:|;|,|`)\d*", g.replace("'", ""))
        if b:
            ev.append((None, BARS[b.group(1)]))
            flats.clear()
            continue
        # notes, possibly with a trailing bar inside the same group e.g. "g.) (;"
        i, notes = 0, []
        while i < len(g):
            ch = g[i]
            nx = g[i + 1] if i + 1 < len(g) else ""
            if ch.lower() in LET and ch not in "":
                if nx == "x":
                    flats.add(ch.lower()); i += 2; continue
                if nx in ("y", "#"):
                    flats.discard(ch.lower()); i += 2; continue
                if nx == "+":
                    i += 2; continue           # custos
                notes.append([pitch(ch), 0.85 if ch.isupper() else 1.0, False])
                i += 1; continue
            if ch == ".":
                k = 1
                while i + k < len(g) and g[i + k] == ".":
                    k += 1
                for n in notes[-k:]:
                    n[1] *= 2
                i += k; continue
            if ch == "_":
                if notes:
                    notes[-1][1] *= 1.6
                i += 1
                while i < len(g) and g[i].isdigit():
                    i += 1
                continue
            if ch == "w":
                if notes:
                    notes[-1][2] = True       # quilisma
                i += 1; continue
            if ch in ",;:`":
                k = 2 if g[i:i + 2] == "::" else 1
                notes.append([None, BARS[g[i:i + k]], False]); flats.clear()
                i += k; continue
            if ch == "z":
                i += 2 if nx in "0-+" else 1; continue
            i += 1
        # note before a quilisma is lengthened
        for j in range(1, len(notes)):
            if notes[j][2] and notes[j - 1][0] is not None:
                notes[j - 1][1] *= 1.6
        ev += [(p, u) for p, u, _ in notes]
    return ev


def write_mp3(ev, mp3_path, target_mid=62, sf=None, program=None, maxsec=None):
    sf = sf or SF2; program = PROGRAM if program is None else program
    ps = [p for p, _ in ev if p is not None]
    lo, hi = min(ps), max(ps)
    base = target_mid - (lo + hi) // 2      # centre the range on D4
    mid = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=int(UNIT * 1e6)))
    tr.append(mido.Message("program_change", program=program, time=0))
    tr.append(mido.Message("control_change", control=91, value=85, time=0))   # reverb
    tr.append(mido.Message("control_change", control=93, value=20, time=0))   # chorus
    total = 0
    rest = 480  # lead-in
    for p, u in ev:
        t = int(u * 480)
        if p is None:
            rest += t; continue
        n = base + p
        if maxsec and total * UNIT / 480 > maxsec:
            break
        tr.append(mido.Message("note_on", note=n, velocity=80, time=rest))
        tr.append(mido.Message("note_off", note=n, velocity=0, time=t - 4))
        rest = 4; total += t
    tr.append(mido.MetaMessage("end_of_track", time=960))
    d = tempfile.mkdtemp()
    mid.save(os.path.join(d, "m.mid"))
    subprocess.run(["fluidsynth", "-ni", "-q", "-r", "44100", "-F", os.path.join(d, "m.wav"), sf,
                    os.path.join(d, "m.mid")], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(d, "m.wav"),
                    "-af", "loudnorm=I=-18:TP=-1.5", "-ac", "1", "-b:a", "96k", mp3_path], check=True)
    shutil.rmtree(d)
    return lo + base, hi + base


def main():
    slug, src = sys.argv[1], sys.argv[2]
    os.makedirs(os.path.join(OUT, "source"), exist_ok=True)
    body, meta = load_gabc(src)
    mode = meta.get("mode") if meta else None
    if mode in (None, "None", "p"):
        mode = None
    open(os.path.join(OUT, "source", slug + ".gabc"), "w", encoding="utf-8").write(
        (f"% GregoBase {meta['url']} (CC0)\n" if meta and meta.get('url') else "") + "%%\n" + body)
    render_png(body, mode, os.path.join(OUT, slug + ".png"))
    print(f"{slug}: rendered")


if __name__ == "__main__":
    main()
