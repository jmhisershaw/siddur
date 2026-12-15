"""Set a pointed Latin text to a psalm tone and write GABC.

Text: one verse per line, mediant marked with ' * '. Accents marked with an acute.
Unmarked polysyllables are accented on the first syllable of a two-syllable word;
monosyllables count as unaccented.

Tone 8G (simple), as in the Liber Usualis 1961 p. 212 (Magnificat 8G) and
p. 776LL (Benedictus): intonation g h, tenor j; mediant 1 accent (k, then j);
termination 2 preparatory syllables (i, j), 1 accent (h), then g.
"""
import re, sys, unicodedata

V = "aeiouyáéíóúýæǽœëï"
ACC = "áéíóúýǽ"
DIPH = ["ae", "oe", "au", "æ", "ǽ", "œ"]


def syllables(word):
    w = word
    low = w.lower()
    # positions of vowel nuclei
    nuclei = []
    i = 0
    while i < len(low):
        c = low[i]
        if c in V:
            # consonantal i/j at word start or between vowels
            prev_vowel = i > 0 and low[i - 1] in V and not (low[i - 1] == "u" and i > 1 and low[i - 2] in "qg")
            if c == "i" and (i == 0 or prev_vowel) and i + 1 < len(low) and low[i + 1] in V:
                i += 1; continue
            # u after q/g before vowel is consonantal
            if c == "u" and i > 0 and low[i - 1] in "qg" and i + 1 < len(low) and low[i + 1] in V:
                i += 1; continue
            j = i + 1
            pair = unicodedata.normalize("NFD", low[i:i + 2]).replace("\u0301", "")
            if pair in ("ae", "oe", "au"):
                j = i + 2
            nuclei.append((i, j))
            i = j; continue
        i += 1
    if len(nuclei) <= 1:
        return [w]
    cuts = []
    for (a, b), (c, d) in zip(nuclei, nuclei[1:]):
        cons = low[b:c]
        n = len(cons)
        if n == 0:
            cut = b
        elif n == 1:
            cut = b
        else:
            # keep mute+liquid, ch/ph/th/qu, gn? (split gn) together at end
            tail2 = cons[-2:]
            if tail2 in ("ch", "ph", "th", "qu") or (tail2[0] in "pbtdcgf" and tail2[1] in "lr"):
                cut = c - 2
            else:
                cut = c - 1
        cuts.append(cut)
    out, p = [], 0
    for cut in cuts:
        out.append(w[p:cut]); p = cut
    out.append(w[p:])
    return out


def is_acc(s):
    return any(ch in ACC for ch in s.lower())


def words_sylls(text):
    """Return list of (syllable, accented, word_end, punctuation)."""
    res = []
    for tok in text.split():
        if not re.search(r"[A-Za-zÀ-ÿæǽœ]", tok):
            if res:
                res[-1][0] += " " + tok if tok not in "*†" else ""
            continue
        m = re.match(r"^(.*?)([,.:;!?]*)$", tok)
        word, punct = m.group(1), m.group(2)
        sy = syllables(word)
        acc = [is_acc(s) for s in sy]
        if word.lower() in ("israël", "israel"):
            acc = [True] + [False] * (len(sy) - 1)
        if not any(acc) and len(sy) >= 2:
            acc[-2] = True
        for k, s in enumerate(sy):
            last = k == len(sy) - 1
            res.append([s + (punct if last else ""), acc[k], last])
    return res


def _join(items):
    words, cur = [], ""
    for txt, end in items:
        cur += txt
        if end:
            words.append(cur); cur = ""
    if cur:
        words.append(cur)
    return words


def tone8G(half1, half2, first_verse=False):
    out = []
    a = words_sylls(half1)
    # mediant: last accented syllable
    acc_idx = max(i for i, s in enumerate(a) if s[1])
    for i, (s, _, _) in enumerate(a):
        if i == 0:
            n = "g"
        elif i == 1 and acc_idx > 1:
            n = "h"
        elif i < acc_idx:
            n = "j"
        elif i == acc_idx:
            n = "k"
        else:
            n = "j"
        if i == len(a) - 1:
            n += "."
        out.append((f"{s}({n})", a[i][2]))
    out = _join(out)
    out.append("*(:)")
    b = words_sylls(half2)
    out2 = []
    acc_idx = max(i for i, s in enumerate(b) if s[1])
    for i, (s, _, _) in enumerate(b):
        if i < acc_idx - 2:
            n = "j"
        elif i == acc_idx - 2:
            n = "i"
        elif i == acc_idx - 1:
            n = "j"
        elif i == acc_idx:
            n = "h"
        else:
            n = "g"
        if i == len(b) - 1:
            n += "."
        out2.append((f"{s}({n})", b[i][2]))
    out += _join(out2)
    out.append("(::)")
    return " ".join(out)


def build(text, clef="c4"):
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    verses = []
    for k, l in enumerate(lines):
        h1, h2 = [x.strip() for x in l.split("*")]
        num = re.match(r"^(\d+)\.\s*", h1)
        prefix = ""
        if num:
            h1 = h1[num.end():]
        verses.append(tone8G(h1, h2, k == 0))
    return f"({clef}) " + "\n".join(verses)


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    body = build(open(src, encoding="utf-8").read())
    open(out, "w", encoding="utf-8").write("name: x;\nmode: 8;\n%%\n" + body + "\n")
    print(body)
