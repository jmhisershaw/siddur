"""Apply a Gregorian psalm tone to a pointed Latin text (verses with '*' mediant, optional '†' flex).

Tone formulas are the standard Vatican psalm tones (as tabulated in the jgabc project,
public domain), written as gabc tokens:
  'x   accented note          xr  open note: repeated for any number of syllables
  first open note = tenor     notes before the tenor (mediant only) = intonation
After the tenor: preparatory notes (no '), accents ('), open notes between/after accents,
and fixed notes after the last accent.
"""
import re, sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from tone import words_sylls  # syllables + accents (acute marks; unmarked 2-syll words on 1st)

TONES = {
    "1": dict(clef="c4", mediant="f gh hr 'ixi hr 'g hr h.", flex="g",
              terms={"D": "hr g f 'gh gr gvFED.", "D2": "hr g f gr 'gf d.", "f": "hr g f 'gh gr gf..",
                     "g": "hr g f 'gh gr g.", "g2": "hr g f 'g gr ghg.", "g3": "hr g f 'g gr g.",
                     "a": "hr g f 'g hr h.", "a2": "hr g f 'g gr gh..", "a3": "hr g f 'gh gr gh.."}),
    "2": dict(clef="f3", mediant="e f hr 'i hr h.", flex="f", terms={"D": "hr g 'e fr f."}),
    "3": dict(clef="c4", mediant="g hj jr 'k jr jr 'ih j.", flex="h",
              terms={"b": "jr h 'j jr i.", "a": "jr h 'j jr ih..", "a2": "jr ji hi 'h gr gh..",
                     "g": "jr ji hi 'h gr g.", "g2": "jr h j i 'h gr g."}),
    "4": dict(clef="c4", mediant="h gh hr g h 'i hr h.", flex="g",
              terms={"g": "hr 'h gr g.", "E": "hr g h ih gr 'gf e."}),
    "4alt": dict(clef="c3", mediant="i hi ir h i 'j ir i.", flex="h",
                 terms={"c": "ir 'i hr h.", "A": "ir h i j 'h fr f.", "A*": "ir h i j 'h fr fg..", "d": "ir h i j 'h ir i."}),
    "5": dict(clef="c3", mediant="d f hr 'i hr h.", flex="f", terms={"a": "hr 'i gr 'h fr f."}),
    "6": dict(clef="c4", mediant="f gh hr 'ixi hr 'g hr h.", flex="g", terms={"F": "hr f gh 'g fr f."}),
    "6alt": dict(clef="c4", mediant="f gh hr g 'h fr f.", flex="g", terms={"F": "hr f gh 'g fr f."}),
    "7": dict(clef="c3", mediant="hg hi ir 'k jr 'i jr j.", flex="h",
              terms={"a": "ir 'j ir 'h hr gf..", "b": "ir 'j ir 'h hr g.", "c": "ir 'j ir 'h hr gh..",
                     "c2": "ir 'j ir 'h hr ih..", "d": "ir 'j ir 'h hr gi.."}),
    "8": dict(clef="c4", mediant="g h jr 'k jr j.", flex="h",
              terms={"G": "jr i j 'h gr g.", "G*": "jr i j 'h gr gh..", "c": "jr h j 'k jr j."}),
    "per": dict(clef="c4", mediant="ixhi hr g ixi h 'g fr f.", flex="g", terms={"": "gr d 'f fr ed.."}),
}


def tokens(formula):
    out = []
    for t in formula.split():
        acc = t.startswith("'")
        t = t.lstrip("'")
        op = t.endswith("r") and not t.endswith("..")
        if op:
            t = t[:-1]
        out.append(dict(n=t, acc=acc, open=op))
    return out


def setline(sylls, formula, intonation=True, flex_note=None):
    """sylls: list of [text, accented, word_end]. Returns list of note strings per syllable."""
    toks = tokens(formula)
    ti = next(i for i, t in enumerate(toks) if t["open"])      # tenor
    inton, tenor, cad = toks[:ti], toks[ti]["n"], toks[ti + 1:]
    if not intonation:
        inton = []
    n = len(sylls)
    notes = [None] * n
    acc_pos = [i for i, s in enumerate(sylls) if s[1]]
    # walk the cadence from the end
    pos = n - 1
    ti_ = len(cad) - 1
    # group cadence into segments split at accents, processed backwards
    acc_toks = [i for i, t in enumerate(cad) if t["acc"]]
    used_acc = acc_pos[-len(acc_toks):] if acc_toks else []
    # too few accents (very short half-verse): drop the earlier accent(s) of the cadence
    # and everything before them, keeping the intonation
    while acc_toks and len(used_acc) < len(acc_toks):
        cut = acc_toks[0]
        nxt = acc_toks[1] if len(acc_toks) > 1 else len(cad)
        cad = cad[nxt:] if len(acc_toks) > 1 else cad
        acc_toks = [i for i, t in enumerate(cad) if t["acc"]]
        # if a single-accent formula still has no accent available, accent the first syllable
        if len(acc_toks) == 1 and not used_acc:
            used_acc = [0]
            break
    # tail after last accent
    for k in range(len(acc_toks) - 1, -1, -1):
        a_tok = acc_toks[k]
        a_syl = used_acc[k]
        nxt_tok = acc_toks[k + 1] if k + 1 < len(acc_toks) else len(cad)
        nxt_syl = used_acc[k + 1] if k + 1 < len(acc_toks) else n
        seg_t = cad[a_tok + 1:nxt_tok]
        seg_s = list(range(a_syl + 1, nxt_syl))
        fixed = [t for t in seg_t if not t["open"]]
        opn = [t for t in seg_t if t["open"]]
        # fixed notes take the last syllables of the segment; open note fills the rest
        if len(seg_s) >= len(fixed):
            fill = seg_s[:len(seg_s) - len(fixed)]
            for s in fill:
                notes[s] = (opn[0]["n"] if opn else fixed[0]["n"].rstrip("."))
            for s, t in zip(seg_s[len(fill):], fixed):
                notes[s] = t["n"]
        else:
            # fewer syllables than notes (e.g. oxytone): stack leftovers on the accent syllable
            extra = fixed[:len(fixed) - len(seg_s)]
            for s, t in zip(seg_s, fixed[len(extra):]):
                notes[s] = t["n"]
            notes[a_syl] = cad[a_tok]["n"] + "".join(t["n"].rstrip(".") for t in extra)
            continue
        notes[a_syl] = cad[a_tok]["n"]
    first_acc = used_acc[0] if acc_toks else n
    first_tok = acc_toks[0] if acc_toks else len(cad)
    prep = cad[:first_tok]
    if not acc_toks:  # formula with no accents: fixed notes at end
        for s, t in zip(range(n - len(prep), n), prep):
            notes[s] = t["n"]
        first_acc = n - len(prep)
        prep = []
    for s, t in zip(range(first_acc - len(prep), first_acc), prep):
        if s >= 0:
            notes[s] = t["n"]
    # intonation then tenor
    for i, t in enumerate(inton):
        if i < n and notes[i] is None:
            notes[i] = t["n"]
    for i in range(n):
        if notes[i] is None:
            notes[i] = tenor
    return notes, tenor


def flexline(sylls, tenor, flex):
    """Flex: tenor to the last accent, following syllables drop to the flex note."""
    notes = [tenor] * len(sylls)
    acc = [i for i, s in enumerate(sylls) if s[1]]
    last = acc[-1] if acc else len(sylls) - 1
    for i in range(last + 1, len(sylls)):
        notes[i] = flex
    if last == len(sylls) - 1:      # oxytone/monosyllable: drop on the final syllable
        notes[-1] = flex
    return notes


def join(sylls, notes):
    words, cur = [], ""
    for (txt, _, end), n in zip(sylls, notes):
        cur += f"{txt}({n})"
        if end:
            words.append(cur); cur = ""
    return " ".join(words)


def verse_gabc(line, tone, term, intonation=True):
    T = TONES[tone]
    h1, h2 = [x.strip() for x in line.split("*")]
    parts = []
    tenor = next(t["n"] for t in tokens(T["mediant"]) if t["open"])
    if "†" in h1:
        f, h1 = [x.strip() for x in h1.split("†")]
        fs = words_sylls(f)
        fn = flexline(fs, tenor, T["flex"])
        # intonation applies to the start of the verse, i.e. the flex segment
        it = tokens(T["mediant"])
        inton = [t["n"] for t in it[:next(i for i, t in enumerate(it) if t["open"])]] if intonation else []
        for i, nn in enumerate(inton[:len(fn)]):
            fn[i] = nn
        parts.append(join(fs, fn) + " †(,)")
        intonation = False
    s1 = words_sylls(h1)
    n1, _ = setline(s1, T["mediant"], intonation)
    n1[-1] = n1[-1] if n1[-1].endswith(".") else n1[-1]
    parts.append(join(s1, n1) + " *(:)")
    s2 = words_sylls(h2)
    n2, _ = setline(s2, T["terms"][term], False)
    parts.append(join(s2, n2) + " (::)")
    return " ".join(parts)


GLORIA = ["Glória Patri, et Fílio, * et Spirítui Sancto.",
          "Sicut erat in princípio, et nunc, et semper, * et in sǽcula sæculórum. Amen."]


def psalm_gabc(lines, tone, term, canticle=False, gloria=True, first_inton=True):
    lines = [l.strip() for l in lines if l.strip()] + (GLORIA if gloria else [])
    out = []
    for i, l in enumerate(lines):
        out.append(verse_gabc(l, tone, term, intonation=(canticle or (i == 0 and first_inton))))
    return f"({TONES[tone]['clef']}) " + "\n".join(out)


if __name__ == "__main__":
    f, tone, term = sys.argv[1:4]
    lines = open(f, encoding="utf-8-sig").read().splitlines()
    print(psalm_gabc(lines, tone, term, canticle="--canticle" in sys.argv))
