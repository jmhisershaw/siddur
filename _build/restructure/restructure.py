"""Restructure the four hour notes into the order of Morning and Evening Prayer (Collins).

Sections keep their text; only headings, a few rubrics and the work-specific lines change.
"""
import re, sys, collections

SRC = "/mnt/user-data/uploads/Siddur"
OUT = "/home/claude/restructure/out"


def parse(path):
    t = open(path, encoding="utf-8").read()
    lines = t.split("\n")
    pre, secs, cur = [], collections.OrderedDict(), None
    for l in lines:
        m = re.match(r"^(#{2,4}) (.*)$", l)
        if m:
            cur = m.group(2)
            assert cur not in secs, ("duplicate heading", cur)
            secs[cur] = [len(m.group(1)), []]
        elif cur is None:
            pre.append(l)
        else:
            secs[cur][1].append(l)
    return pre, secs


class Note:
    def __init__(self, name):
        self.name = name
        self.pre, self.secs = parse(f"{SRC}/{name}.md")
        self.used = set()
        self.out = []

    def sec(self, old, new=None, level=None, body=None, prepend=None, edit=None):
        lv, b = self.secs[old]
        self.used.add(old)
        b = list(b) if body is None else body.split("\n")
        if prepend:
            while b and b[0] == "":
                b.pop(0)
            b = prepend.split("\n") + [""] + b
        text = "\n".join(b)
        for a, c in (edit or []):
            assert a in text, (self.name, old, a)
            text = text.replace(a, c)
        self.out.append("#" * (level or lv) + " " + (new or old))
        self.out.append(text.rstrip("\n") + "\n")

    def new(self, heading, level, text):
        self.out.append("#" * level + " " + heading)
        self.out.append("\n" + text.strip("\n") + "\n")

    def drop(self, old):
        self.used.add(old)

    def write(self, pre_edits=()):
        pre = "\n".join(self.pre)
        for a, c in pre_edits:
            assert a in pre, (self.name, a); pre = pre.replace(a, c)
        missing = [h for h in self.secs if h not in self.used]
        assert not missing, (self.name, "unplaced sections", missing)
        body = pre.rstrip("\n") + "\n\n" + "\n".join(self.out)
        body = re.sub(r"\n{3,}", "\n\n", body)
        open(f"{OUT}/{self.name}.md", "w", encoding="utf-8").write(body.rstrip("\n") + "\n")


ANT = "> [!antiphon] Antiphon (Collins)\n> *Paste from Morning and Evening Prayer.*"
DEUS = ("*Deus, in adiutorium meum intende. Domine, ad adiuvandum me festina.*\n"
        "O God, come to my aid. O Lord, make haste to help me.\n"
        "*Glory to the Father…*")

# ---------------------------------------------------------------- Morning
m = Note("01 Morning - Shacharit and Lauds")
m.sec("I. On waking", "Before the Office: on waking",
      prepend="*Said on waking, before the hour itself begins.*")
for h in ["Modeh Ani ◆", "Washing the hands", "Elohai Neshamah – The soul you gave me", "Birchot HaShachar – Morning blessings"]:
    m.sec(h)
m.sec("Birchot HaTorah – Blessings over the Torah ◆", edit=[
    ("*Say these before any study. They make the day's research a commandment fulfilled.*",
     "*Say these once each morning, before reading Scripture. They cover the day's Torah, however little time there is for it.*"),
    ("*Then read the priestly blessing (Num 6:24–26) as the first Torah study of the day.*",
     "*Then read the priestly blessing (Num 6:24–26) as the day's first words of Torah.*")])
m.sec("Hareini – I bind myself (optional)")
m.sec("II. The invitatory (the shared hinge) ◆", "1. Introduction and invitatory ◆")
m.sec("Psalm 95 – Venite")
m.new("2. Hymn", 2, "*A hymn from Morning and Evening Prayer. On Shabbat, Sundays and feasts, the Gloria: the Church's great morning hymn, still sung at daybreak in the Eastern Church.*")
m.sec("Gloria (Shabbat, Sundays and feasts)")
m.sec("III. Psalms of praise", "3. Psalmody", body="\n".join([
    "", "- **Full:** the psalms of the day from [[17 Psalter]], each with its antiphon: a psalm, an Old Testament canticle and a psalm. The app sets them out here.",
    "- ◆ **Short:** Psalm 150, the last of the *Laudate* psalms with which Pesukei de-Zimra ends.", ""]))
m.sec("Psalm 150 ◆")
m.sec("IV. The Shema and its blessings", "4. The word: the Shema and its blessings")
m.sec("V. The Amidah", "5. The Amidah (once a day) ◆", prepend="*Prayed once a day, here in the morning, straight after \"who redeemed Israel\".*")
m.sec("VI. The word", "6. Reading and responsory")
m.sec("VII. Benedictus – Song of Zechariah (Luke 1:68–79) ◆", "7. Benedictus – Song of Zechariah (Luke 1:68–79) ◆", prepend=ANT)
m.sec("VII-b. The Apostles' Creed (full days, Sundays)", "The Apostles' Creed (full days, Sundays)", level=3)
m.sec("VIII. Intercessions ◆", "8. Intercessions ◆", edit=[
    ("- For my study and teaching, that it may serve truth and love.",
     "- For my work today and the people I work with, that it may serve truth and love.")])
m.sec("IX. Our Father", "9. Our Father")
m.sec("X. Concluding prayer and blessing ◆", "10. Concluding prayer and dismissal ◆", edit=[
    ("Guard us in all we do and teach, that our words may be true", "Guard us in all we do and make, that our words may be true")])
m.sec("Aleinu (optional, full days)", "After the Office: Aleinu (optional, full days)", level=2, edit=[
    ("*Study as prayer:* the morning study block follows straight on. The Torah blessings above cover the day's study.",
     "*Into the day:* work begins from here. The Torah blessings above cover whatever Scripture you read today.")])
m.write()

# ---------------------------------------------------------------- Afternoon
a = Note("02 Afternoon - Mincha and Midday Prayer")
a.sec("1. Opening ◆", "1. Introduction ◆")
a.new("2. Hymn", 2, "*A short hymn, if you wish. Morning and Evening Prayer has no midday hour; this one follows its pattern.*")
a.new("3. Psalmody", 2, "*Ashrei, then the day's letter of Psalm 119, the Torah psalm the Church prays at the Little Hours.*")
a.sec("2. Ashrei ◆", "Ashrei ◆", level=3, edit=[("> **For the Second Temple scholar.**", "> **The missing *nun* verse.**")])
a.sec("3. Midday psalm: Psalm 119", "Psalm 119: the day's letter", level=3)
a.sec("Example: א Aleph (Ps 119:1–8)", level=4)
a.drop("4. The Amidah")
a.sec("5. Short reading and prayer ◆", "4. Reading and concluding prayer ◆")
a.new("After the Office", 2, "*The Amidah is prayed once a day, in the morning. At this hour, when there is time:*")
a.sec("4-b. Prayer for the Restoration of Zion (optional)", "Prayer for the Restoration of Zion (optional)", level=3,
      edit=[("*After the Amidah, as desired:", "*As desired:")])
a.sec("Aleinu", level=3)
a.write(pre_edits=[("can be prayed at a desk in the library", "can be prayed at your desk")])

# ---------------------------------------------------------------- Evening
e = Note("03 Evening - Maariv and Vespers")
e.sec("1. Lighting the lamp (Lucernarium) ◆", "1. Introduction and the lamp ◆", body="\n".join(
    [""] + e.secs["1. Lighting the lamp (Lucernarium) ◆"][1][:] + ["", DEUS, ""]))
e.sec("Phos Hilaron – O gladsome light", "2. Hymn: Phos Hilaron – O gladsome light", level=2)
e.sec("3. Evening psalm", "3. Psalmody", body="\n".join([
    "", "- **Full:** Psalm 141, the Church's evening psalm since the fourth century, then the psalms of the day from [[17 Psalter]]: two psalms and a New Testament canticle, each with its antiphon. The app sets them out here.",
    "- ◆ **Short:** Psalm 141, then Psalm 121 (below) or Psalm 134 (see [[04 Night - Bedtime Shema and Compline]]).", ""]))
e.sec("2. Psalm 141 – The evening offering ◆", "Psalm 141 – The evening offering ◆", level=3)
e.sec("Psalm 121")
e.sec("4. The Shema and its evening blessings", "4. The word: the Shema and its evening blessings")
e.drop("5. The Amidah (full form only)")
e.sec("6. Short reading", "5. Reading and responsory", body="\n".join(
    e.secs["6. Short reading"][1] + ["- **Responsory** from Morning and Evening Prayer.", ""]))
e.sec("7. Magnificat – Song of Mary (Luke 1:46–55) ◆", "6. Magnificat – Song of Mary (Luke 1:46–55) ◆", prepend=ANT)
e.sec("7-b. Spiritual communion (optional)", "Spiritual communion (optional)", level=3)
e.sec("8. Intercessions ◆", "7. Intercessions ◆")
e.sec("9. Our Father ◆", "8. Our Father ◆")
e.sec("10. Concluding prayer ◆", "9. Concluding prayer and dismissal ◆", body="\n".join(
    e.secs["10. Concluding prayer ◆"][1] + ["", "Let us bless the Lord. — Thanks be to God.", ""]))
e.sec("11. Blessing the children", "After the Office: blessing the children")
e.write()

# ---------------------------------------------------------------- Night
n = Note("04 Night - Bedtime Shema and Compline")
n.sec("9. With your daughter ◆", "Before the Office: with your daughter ◆",
      prepend="*At her bedtime, before your own Night Prayer.*")
n.sec("The angels around the bed")
n.sec("Guardian angel prayer")
n.sec("1. Opening ◆", "1. Introduction ◆")
n.sec("2. Forgiving and being forgiven ◆", "2. Examination of conscience ◆")
for h in ["I forgive (Ribbono shel Olam)", "Examination ◆", "I confess", "Litany"]:
    n.sec(h)
n.new("3. Hymn", 2, "*A hymn from Night Prayer in Morning and Evening Prayer, if you wish.*")
n.sec("3. Psalms", "4. Psalmody", body="\n".join([
    "", "*The psalms follow the weekly cycle of Night Prayer: Sunday, Psalm 91; Monday, 86; Tuesday, 143; Wednesday, 31 and 130; Thursday, 16; Friday, 88; Saturday, 4 and 134. They are in [[17 Psalter#Night Prayer]], and the app sets them out here.*",
    "", "*Psalm 91, the psalm of the bedtime Shema, is said every night as well.*", ""]))
n.sec("Every night: Psalm 91 ◆", edit=[("> **Second Temple note.**", "> **Note.**")])
n.sec("Saturday night: Psalm 4:9 and Psalm 134")
n.sec("4. The Shema ◆", "5. The word: the Shema ◆")
n.sec("Hashkiveinu (if Maariv was not prayed)")
n.sec("5. Short reading", "6. Reading")
n.sec("6. Responsory ◆", "7. Responsory ◆")
n.sec("7. Nunc Dimittis – Song of Simeon (Luke 2:29–32) ◆", "8. Nunc Dimittis – Song of Simeon (Luke 2:29–32) ◆",
      edit=[("a fitting prayer for a father at bedtime", "a fitting prayer for a parent at bedtime")])
n.sec("8. Concluding prayer ◆", "9. Concluding prayer and blessing ◆")
n.sec("Marian antiphon (optional; pray it with your husband)", "10. Marian antiphon (optional; pray it with your husband)", level=2)
n.sec("10. Hamapil – the last words before sleep ◆", "11. Hamapil – the last words before sleep ◆")
n.write()
print("ok")
