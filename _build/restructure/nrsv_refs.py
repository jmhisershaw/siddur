"""Replace the NRSV paste slots with a reference to read in your own NRSV."""
import re, sys
SLOT = "> [!nrsv]- English (NRSV)\n> *Paste from your NRSV.*\n"
HOURS = {"Psalm 95 – Venite": "Psalm 95", "Psalm 150": "Psalm 150", "7. Benedictus": "Luke 1:68–79",
         "Ashrei": "Psalm 145", "Example: א Aleph": "Psalm 119:1–8", "Psalm 141": "Psalm 141", "Psalm 121": "Psalm 121",
         "6. Magnificat": "Luke 1:46–55", "Every night: Psalm 91": "Psalm 91",
         "Saturday night: Psalm 4:9 and Psalm 134": "Psalm 4:8 and Psalm 134", "8. Nunc Dimittis": "Luke 2:29–32",
         "17 December": "Isaiah 11:2", "18 December": "Isaiah 33:22", "19 December": "Isaiah 11:10", "20 December": "Isaiah 22:22",
         "21 December": "Malachi 4:2", "22 December": "Jeremiah 10:7", "23 December": "Isaiah 7:14"}
BOOKS = {"Is": "Isaiah", "Dan": "Daniel", "Ex": "Exodus", "Deut": "Deuteronomy", "Jer": "Jeremiah", "Ezek": "Ezekiel", "Tob": "Tobit",
         "Sir": "Sirach", "Jdt": "Judith", "Hab": "Habakkuk", "1 Sam": "1 Samuel", "1 Chr": "1 Chronicles", "Wis": "Wisdom",
         "Phil": "Philippians", "Eph": "Ephesians", "Col": "Colossians", "Rev": "Revelation", "1 Pet": "1 Peter", "1 Tim": "1 Timothy"}
def ref_for(heading):
    for k, v in HOURS.items():
        if heading.startswith(k):
            return v
    m = re.match(r"Psalm (\d+)(?::([\d–, ]+))?", heading)
    if m:
        return f"Psalm {m.group(1)}" + (f":{m.group(2)} (Hebrew verse numbers; in the NRSV they may be one or two lower)" if m.group(2) else "")
    m = re.match(r"Canticle: (.+)", heading)
    if m:
        r = m.group(1)
        for a, b in sorted(BOOKS.items(), key=lambda x: -len(x[0])):
            r = re.sub(rf"^{re.escape(a)} ", b + " ", r)
        return r
    raise SystemExit(f"no reference for heading: {heading}")
for path in sys.argv[1:]:
    t = open(path, encoding="utf-8").read(); out = []; last = ""; n = 0
    lines = t.split("\n"); i = 0
    while i < len(lines):
        l = lines[i]
        h = re.match(r"^#{1,6} (.*)$", l)
        if h: last = h.group(1).strip()
        if l == "> [!nrsv]- English (NRSV)" and i + 1 < len(lines) and lines[i + 1].startswith("> *Paste from your NRSV"):
            out.append(f"*English: {ref_for(last)}, in your Bible.*"); i += 2; n += 1; continue
        out.append(l); i += 1
    open(path, "w", encoding="utf-8").write("\n".join(out)); print(path.split("/")[-1], n)
