import os, re, sys, pickle, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptone import psalm_gabc

HERE = os.path.dirname(os.path.abspath(__file__))
PS = os.path.join(HERE, "jgabc", "psalms")
C = pickle.load(open(os.path.join(HERE, "gb", "chants.pkl"), "rb"))
LETTERS = ["Aleph", "Beth", "Gimel", "Daleth", "He", "Vau", "Zain", "Heth", "Teth", "Jod", "Caph",
           "Lamed", "Mem", "Nun", "Samech", "Ain", "Phe", "Sade", "Coph", "Res", "Sin", "Tau"]


def antiphon(i):
    g = "".join(e["content"] for e in C[i]["gabc"]["elements"] if e["type"] == "gabc")
    g = re.sub(r"<eu>.*?</eu>\([^)]*\)", "", g, flags=re.S)
    g = re.sub(r"\s*E\([^)]*\)\s*u\([^)]*\)\s*o\([^)]*\)\s*u\([^)]*\)\s*a\([^)]*\)\s*e\.?\([^)]*\)", "", g)
    g = re.sub(r"\(::\)\s*\(::\)", "(::)", g)
    return g.strip()


def lines(n, a=None, b=None):
    L = [l.strip() for l in open(os.path.join(PS, f"{n:03d}.txt"), encoding="utf-8-sig") if l.strip()]
    return L[(a or 1) - 1:(b or len(L))]


# slug: (vulgate psalm, from, to, tone, termination, antiphon id or None, gloria)
JOBS = {
    "ps-150": (150, None, None, "8", "G", None, True),
    "ps-144-exaltabo": (144, None, None, "8", "G", None, True),
    "ps-140-domine-clamavi": (140, None, None, "8", "c", 2040, True),
    "ps-120-levavi": (120, None, None, "8", "G", None, True),
    "ps-004-in-pace": (4, 9, 10, "8", "G", None, True),
    "ps-133-ecce-nunc": (133, None, None, "8", "G", None, True),
    "ps-090-qui-habitat": (90, None, None, "8", "G", None, True),
    "ps-091-bonum-est": (91, None, None, "8", "G", None, True),
    "ps-125-in-convertendo": (125, None, None, "8", "G", None, True),
    "ps-136-super-flumina": (136, None, None, "8", "G", None, True),
    "hallel-112-laudate-pueri": (112, None, None, "7", "c", 7688, True),
    "hallel-113a-in-exitu": (113, 1, 8, "per", "", 10440, False),
    "hallel-113b-non-nobis": (113, 9, None, "per", "", None, True),
    "hallel-114-dilexi": (114, None, None, "8", "G", None, True),
    "hallel-115-credidi": (115, None, None, "8", "G", None, True),
    "hallel-116-laudate-dominum": (116, None, None, "8", "G", None, True),
    "hallel-117-confitemini": (117, None, None, "3", "g2", 8097, True),
}
for k, name in enumerate(LETTERS):
    JOBS[f"ps-118-{k + 1:02d}-{name.lower()}"] = (118, k * 8 + 1, k * 8 + 8, "2", "D", None, True)

MODE = {"per": None}


def build(slug):
    n, a, b, tone, term, ant, gl = JOBS[slug]
    body = psalm_gabc(lines(n, a, b), tone, term, gloria=gl)
    if ant:
        body = antiphon(ant) + "\n" + body
    mode = MODE.get(tone, tone.rstrip("alt"))
    path = os.path.join(HERE, "texts", slug + ".gabc")
    open(path, "w", encoding="utf-8").write((f"mode: {mode};\n" if mode else "") + "%%\n" + body + "\n")
    r = subprocess.run([sys.executable, os.path.join(HERE, "chant.py"), slug, path], capture_output=True, text=True)
    print(slug, (r.stdout.strip().splitlines() or ["?"])[-1], r.returncode)


if __name__ == "__main__":
    for s in (sys.argv[1:] or JOBS):
        build(s)
