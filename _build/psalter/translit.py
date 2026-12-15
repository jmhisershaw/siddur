"""Modern-Israeli transliteration of pointed Hebrew, in the Siddur's house style.

Style (learned from the book's own lines): no doubled consonants; ch = chet/khaf; tz = tsade;
apostrophe between vowels (ha'olam, la'av); vocal shva = e; the divine name read Adonai.
"""
import re, unicodedata

SHVA, HATAF_PATAH, HATAF_SEGOL, HATAF_QAMATS = "ְ", "ֲ", "ֱ", "ֳ"
HIRIQ, TSERE, SEGOL, PATAH, QAMATS, HOLAM, HOLAM_HASER, QUBUTS = "ִ", "ֵ", "ֶ", "ַ", "ָ", "ֹ", "ֺ", "ֻ"
DAGESH, SHIN_DOT, SIN_DOT, MAQAF, QAMATS_Q = "ּ", "ׁ", "ׂ", "־", "ׇ"
VOWEL = {HIRIQ: "i", TSERE: "e", SEGOL: "e", PATAH: "a", QAMATS: "a", HOLAM: "o", HOLAM_HASER: "o", QUBUTS: "u",
         HATAF_PATAH: "a", HATAF_SEGOL: "e", HATAF_QAMATS: "o", QAMATS_Q: "o"}
CONS = {"א": "", "ב": "v", "ג": "g", "ד": "d", "ה": "h", "ו": "v", "ז": "z", "ח": "ch", "ט": "t", "י": "y",
        "כ": "ch", "ך": "ch", "ל": "l", "מ": "m", "ם": "m", "נ": "n", "ן": "n", "ס": "s", "ע": "", "פ": "f", "ף": "f",
        "צ": "tz", "ץ": "tz", "ק": "k", "ר": "r", "ש": "sh", "ת": "t"}
HARD = {"ב": "b", "כ": "k", "ך": "k", "פ": "p", "ף": "p"}
GUTT = set("אע")


def clean(s):
    # drop cantillation (0591-05AF), meteg (05BD), rafe, and other marks we don't use
    return "".join(ch for ch in s if not ("֑" <= ch <= "֯" or ch in "ֽֿׅׄ֫"))


def letters(word):
    """[(letter, set_of_marks)]"""
    out = []
    for ch in word:
        if "א" <= ch <= "ת":
            out.append([ch, set()])
        elif out and "֑" <= ch <= "ׇ":
            out[-1][1].add(ch)
    return out


def word_tr(word):
    if re.fullmatch(r"[^א-ת]+", word):
        return word
    bare = re.sub(r"[^א-ת]", "", word)
    if bare in ("יהוה", "יהוה") or bare.endswith("יהוה") or bare == "אדני":
        pre = word_tr(word[:word.index("י")]) if bare.endswith("יהוה") and len(bare) > 4 else ""
        return pre + ("'" if pre and pre[-1] in "aeiou" else "") + "Adonai"
    L = letters(word)
    out, prev_vowel, prev_shva = [], False, False
    n = len(L)
    i = 0
    while i < n:
        c, m = L[i]
        last = i == n - 1
        nxt = L[i + 1] if i + 1 < n else None
        vowel = next((VOWEL[x] for x in m if x in VOWEL), None)
        shva = SHVA in m
        # vav as vowel letter
        if c == "ו" and DAGESH in m and not vowel and not (i == 0 and False):
            if i > 0 and (L[i - 1][1] & set(VOWEL)) and not (L[i - 1][1] & {SHVA}):
                out.append("v")  # vav with dagesh after a vowel: consonant (rare)
            else:
                out.append("u"); prev_vowel, prev_shva = True, False; i += 1; continue
        if c == "ו" and HOLAM in m and not (m & (set(VOWEL) - {HOLAM})):
            if i > 0 and not (L[i - 1][1] & (set(VOWEL) | {SHVA})):
                out.append("o"); prev_vowel, prev_shva = True, False; i += 1; continue
        # yod as vowel letter
        if c == "י" and not vowel and not shva and DAGESH not in m and i > 0:
            pv = L[i - 1][1]
            if HIRIQ in pv:
                prev_vowel = True; i += 1; continue
            if SEGOL in pv:
                prev_vowel = True; i += 1; continue
            if TSERE in pv:
                out.append("i"); prev_vowel = True; i += 1; continue
            if (PATAH in pv or QAMATS in pv) and (last or (i + 1 < n and L[i + 1][0] == "ו" and i + 1 == n - 1)):
                if i + 1 < n and L[i + 1][0] == "ו":   # -ָיו
                    out.append("v"); i += 2; continue
                out.append("i"); prev_vowel = True; i += 1; continue
        # silent final he (no mappiq) and silent aleph without vowel
        if c == "ה" and last and DAGESH not in m and not vowel:
            if out and out[-1] in ("a","e","o","i"):
                out.append("h")
            i += 1; continue
        if c == "א" and not vowel and not shva:
            vv = nxt is not None and nxt[0] == "ו" and (HOLAM in nxt[1] or DAGESH in nxt[1])
            if i > 0 and out and out[-1] in ("e", "a") and nxt is not None and nxt[0] == "ל":
                out.append("'e")
            elif vv and prev_vowel:
                out.append("'")
            i += 1; continue
        # consonant
        if c == "ש":
            cons = "s" if SIN_DOT in m else "sh"
        elif c in HARD and DAGESH in m:
            cons = HARD[c]
        else:
            cons = CONS[c]
        vav_vowel = nxt is not None and nxt[0] == "ו" and (HOLAM in nxt[1] or DAGESH in nxt[1]) and not (nxt[1] & (set(VOWEL) - {HOLAM}))
        if c in GUTT and (vowel or (vav_vowel and not shva)) and prev_vowel:
            cons = "'"
        # furtive patah on final chet/ayin/he
        if last and c in "חעה" and PATAH in m and i > 0:
            out.append("a" + {"ח": "ch", "ע": "", "ה": "h"}[c]); prev_vowel = False; i += 1; continue
        out.append(cons)
        if vowel == "a" and QAMATS in m and i + 2 < n and c + nxt[0] + L[i + 2][0] in ("קדש", "חכמ", "אזנ", "צהר", "חפש") and SHVA in nxt[1]:
            vowel = "o"
        if vowel == "a" and QAMATS in m and c in "כך" and nxt is not None and nxt[0] == "ל" and i + 2 >= n:
            vowel = "o"
        if vowel:
            out.append(vowel); prev_vowel, prev_shva = True, False
        elif shva:
            vocal = (i == 0) or prev_shva or (DAGESH in m and prev_vowel and c not in "בגדכפת" or (DAGESH in m and prev_vowel and i > 0)) or (nxt is not None and nxt[0] == c)
            if i == 1 and L[0][0] == "ו" and DAGESH in L[0][1]:
                vocal = False                      # u- prefix: ul-, uv-
            if last:
                vocal = False
            if vocal:
                out.append("e"); prev_vowel, prev_shva = True, False
            else:
                prev_vowel, prev_shva = False, True
        else:
            prev_vowel, prev_shva = False, False
        i += 1
    s = "".join(out)
    s = re.sub(r"(?<=[aeiou])'(?=[aeiou])", "'", s)
    return s


def translit(line):
    line = clean(unicodedata.normalize("NFC", line)).replace("׃", ".").replace(MAQAF, "-").replace("׀", "")
    toks = re.split(r"(\s+|-|[,.;:!?–—])", line)
    s = "".join(word_tr(t) if re.search(r"[א-ת]", t) else t for t in toks)
    s = re.sub(r"\s+", " ", s).strip()
    for a, b in (("yerushalim", "yerushalayim"), ("tziyon", "tzion"), ("mosheh", "moshe")):
        s = re.sub(a, b, s)
    return s[:1].upper() + s[1:] if s else s


if __name__ == "__main__":
    import json, sys
    pairs = json.load(open("/home/claude/app/pairs.json"))
    def norm(x): return re.sub(r"[^a-z' ]", "", x.lower().replace("-", " ")).split()
    tot = ok = 0; bad = {}
    for h, t in pairs:
        a, b = norm(translit(h)), norm(t)
        if len(a) != len(b):
            continue
        for x, y in zip(a, b):
            tot += 1; ok += x == y
            if x != y: bad[(x, y)] = bad.get((x, y), 0) + 1
    print(f"word accuracy {ok}/{tot} = {ok/tot:.1%}")
    for (x, y), c in sorted(bad.items(), key=lambda kv: -kv[1])[:40]:
        print(c, x, "->", y)
