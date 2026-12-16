"""Build the Siddur web app's data from the Obsidian vault.

Outputs (in ./site): book.json, engine.js, Music/*.png (optimised).
"""
import json, os, re, html, shutil
import markdown
from PIL import Image

VAULT = os.environ.get("SIDDUR_VAULT", "/mnt/user-data/uploads/Siddur")
PNG_SRC = "/home/claude/music/out"
OUT = "/home/claude/app/site"
KEYS = {"m": "01 Morning - Shacharit and Lauds", "a": "02 Afternoon - Mincha and Midday Prayer",
        "e": "03 Evening - Maariv and Vespers", "n": "04 Night - Bedtime Shema and Compline",
        "am": "07 The Amidah", "sh": "08 The Shema and Its Blessings", "sb": "09 Shabbat at Home",
        "ps": "11 Psalm 119 by Letter", "ro": "12 The Rosary", "bm": "13 Birkat HaMazon", "hl": "14 Hallel",
        "sa": "15 Shabbat and Festival Amidah", "fo": "16 Fast Days and the Omer", "pt": "17 Psalter", "ix": "00 Index and Principles"}
BYNAME = {v: k for k, v in KEYS.items()}
HEB = re.compile(r"[֐-׿]")


def read(name):
    t = open(os.path.join(VAULT, name + ".md"), encoding="utf-8").read()
    return re.sub(r"^---\n.*?\n---\n", "", t, count=1, flags=re.S)


def split_sections(md):
    """[(level, heading, body_lines)] with level 0 for text before the first heading."""
    out, cur = [], [0, "", []]
    for line in md.split("\n"):
        m = re.match(r"^(#{1,4}) (.*)$", line)
        if m:
            out.append(cur)
            cur = [len(m.group(1)), m.group(2).strip(), []]
        else:
            cur[2].append(line)
    out.append(cur)
    return out


def norm(h):
    return re.sub(r"\s*◆\s*$", "", h).strip().lower()


def section_md(name, heading, depth=0):
    """Markdown of a heading's section including its subsections (for embeds)."""
    secs = split_sections(read(name))
    for i, (lv, h, body) in enumerate(secs):
        if lv and norm(h) == norm(heading):
            lines = [f"{'#' * max(lv, 3)} {h}"] + body
            for lv2, h2, b2 in secs[i + 1:]:
                if lv2 and lv2 <= lv:
                    break
                lines += [f"{'#' * max(lv2, 3)} {h2}"] + b2
            return "\n".join(lines)
    return f"*(Missing: {name} › {heading})*"


def resolve_embeds(md):
    def rep(m):
        target = m.group(1)
        if target.endswith(".png"):
            return m.group(0)
        name, _, heading = target.partition("#")
        return section_md(name, heading) if heading else read(name)
    return re.sub(r"^!\[\[([^\]]+)\]\]\s*$", rep, md, flags=re.M)


def inline(md):
    md = re.sub(r"!\[\[([^\]|]+\.png)\]\]", lambda m: f'<img src="Music/{m.group(1)}" alt="Staff notation" loading="lazy">', md)

    def link(m):
        target, _, alias = m.group(1).partition("|")
        name, _, heading = target.partition("#")
        key = BYNAME.get(name)
        label = alias or (heading or re.sub(r"^\d+ ", "", name))
        if not key:
            return html.escape(label)
        return f'<a class="xref" href="#" data-f="{key}" data-s="{html.escape(heading)}">{html.escape(re.sub(r" ◆$", "", label))}</a>'
    return re.sub(r"\[\[([^\]]+)\]\]", link, md)


def callouts(md):
    """> [!music]- Title + quoted lines -> <details>."""
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        m = re.match(r"^> \[!(\w+)\]([-+]?) ?(.*)$", lines[i])
        if m:
            body = []
            i += 1
            while i < len(lines) and lines[i].startswith(">"):
                body.append(re.sub(r"^> ?", "", lines[i])); i += 1
            inner = md2html("\n".join(body))
            op = "" if m.group(2) == "-" else " open"
            out += ["", f'<details class="{m.group(1)}"{op}><summary>{html.escape(m.group(3))}</summary>{inner}</details>', ""]
            continue
        out.append(lines[i]); i += 1
    return "\n".join(out)


def obsidianish(md):
    """Obsidian starts a list, table or quote without a blank line before it; Markdown does not."""
    out, prev = [], ""
    for line in md.split("\n"):
        starts = re.match(r"^\s*([-*+] |\d+[.)] |\||>)", line)
        prev_same = re.match(r"^\s*([-*+] |\d+[.)] |\||>)", prev)
        if starts and prev.strip() and not prev_same:
            out.append("")
        out.append(line)
        prev = line
    return "\n".join(out)


def md2html(md):
    h = markdown.markdown(obsidianish(md), extensions=["tables", "sane_lists", "nl2br"])
    # bilingual tables: stack on phones; Hebrew cells right-to-left; transliteration on its own line
    h = h.replace("<table>", '<table class="bi">')
    h = re.sub(r"<td>(.*?)</td>", lambda m: ('<td class="he" lang="he" dir="rtl">' if HEB.match(re.sub(r"<sup>.*?</sup>|<[^>]+>", "", m.group(1)).lstrip("( *0123456789:")) else "<td>") + m.group(1) + "</td>", h, flags=re.S)
    h = re.sub(r"(<td[^>]*>)(.*?)(</td>)", lambda m: m.group(1) + re.sub(r"<br\s*/?>\s*<em>(.*?)</em>", r'<em class="tl" dir="ltr">\1</em>', m.group(2)) + m.group(3), h, flags=re.S)
    return h


PASTE = re.compile(r"^> \[!(nrsv|antiphon)\][-+]? ?[^\n]*\n> \*Paste from[^\n]*\*\n?", re.M)


def day_specific(text):
    """Pull out the `%% when: flag %%` marker, drop Obsidian comments and empty paste slots.
    Where an NRSV text has been pasted, it replaces the book's own English for that passage."""
    m = re.search(r"%%\s*when:\s*([\w-]+)\s*%%", text)
    when = m.group(1) if m else None
    text = re.sub(r"%%.*?%%\n?", "", text, flags=re.S)
    text = PASTE.sub("", text)
    if re.search(r"^> \[!nrsv\]", text, re.M):
        # the NRSV is in: keep the Hebrew column of tables and drop the book's own English
        lines = text.split("\n")
        k0 = next(i for i, l in enumerate(lines) if l.startswith("> [!nrsv]"))
        for i, l in enumerate(lines[:k0]):
            if l.startswith("|") and l.count("|") >= 3:
                lines[i] = "|" + l.split("|")[1] + "|"
        text = "\n".join(lines)
        lines = text.split("\n")
        k = next(i for i, l in enumerate(lines) if l.startswith("> [!nrsv]"))
        j = k - 1
        while j >= 0 and not lines[j].strip():
            j -= 1
        top = j
        while top >= 0 and lines[top].strip() and not re.match(r"^[|>*#]", lines[top]):
            top -= 1
        if top < j:  # a block of plain prose right above the NRSV: the book's own translation
            del lines[top + 1:j + 1]
        text = "\n".join(lines)
        text = text.replace("*(My translation from the Greek.)*", "")
        text = re.sub(r"^> \[!nrsv\]-", "> [!nrsv]", text, flags=re.M)  # show it open
    return text, when


def build_file(key):
    name = KEYS[key]
    md = resolve_embeds(read(name))
    secs = split_sections(md)
    out, stack = [], []
    for idx, (lv, h, body) in enumerate(secs):
        while stack and stack[-1][0] >= lv and lv:
            stack.pop()
        anc_short = any("◆" in x[1] for x in stack)
        own = "◆" in h
        text, when = day_specific("\n".join(body))
        sec = {"lv": lv, "h": re.sub(r"\s*◆\s*$", "", h), "dia": own, "short": own or anc_short,
               "html": md2html(callouts(inline(text))) if text.strip() else ""}
        if when:
            sec["when"] = when
        out.append(sec)
        if lv:
            stack.append((lv, h))
    # mark ancestors of short sections so their headings show in short form
    for i, s in enumerate(out):
        s["ctx"] = False
    for i, s in enumerate(out):
        if s["short"]:
            lv = s["lv"]
            for j in range(i - 1, -1, -1):
                if out[j]["lv"] and out[j]["lv"] < lv:
                    out[j]["ctx"] = True; lv = out[j]["lv"]
    title = secs[1][1] if len(secs) > 1 and secs[1][0] == 1 else re.sub(r"^\d+ ", "", name)
    out = [s for s in out if not (s["lv"] == 1)]
    return {"title": title, "name": re.sub(r"^\d+ ", "", name), "sections": out}


def main():
    os.makedirs(os.path.join(OUT, "Music"), exist_ok=True)
    book = {k: build_file(k) for k in KEYS}
    json.dump(book, open(os.path.join(OUT, "book.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    used = set()
    for k in book:
        for s in book[k]["sections"]:
            used |= set(re.findall(r'src="Music/([^"]+)"', s["html"]))
    for f in sorted(used):
        im = Image.open(os.path.join(PNG_SRC, f)).convert("L")
        im = im.resize((1100, round(im.height * 1100 / im.width)), Image.LANCZOS)
        im.quantize(colors=8).save(os.path.join(OUT, "Music", f), optimize=True)
    src = open(os.path.join(VAULT, ".obsidian/plugins/siddur-today/main.js"), encoding="utf-8").read().split("\n")
    end = next(i for i, l in enumerate(src) if l.startswith("// ---------- Obsidian plugin"))
    engine = "\n".join(src[:end]) + "\nwindow.TD=TD;TD.load(HEBCAL,VICARIATE);\n"
    open(os.path.join(OUT, "engine.js"), "w", encoding="utf-8").write(
        "/* Calendar engine from Aaron Shaw's 'Siddur and Office: Today' Obsidian plugin (v1.1.0), with its headings updated for the Collins order. */\n" + engine)
    size = sum(os.path.getsize(os.path.join(OUT, "Music", f)) for f in used)
    print("sections", sum(len(b["sections"]) for b in book.values()), "images", len(used), f"{size/1e6:.1f} MB",
          "book.json", f"{os.path.getsize(os.path.join(OUT, 'book.json'))/1e3:.0f} KB")
    missing = [(k, s["h"]) for k in book for s in book[k]["sections"] if "Missing:" in s["html"]]
    print("missing embeds", missing)


if __name__ == "__main__":
    main()
