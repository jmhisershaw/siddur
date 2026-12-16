"""Add the liturgical year to the hour notes: day conditions, seasonal invitatory, O antiphons,
seasonal Marian antiphons and NRSV slots. Works on the restructured notes in ./out.

A line `%% when: <flag> %%` at the top of a section tells the app to show that section (and the
headings under it) only on days when <flag> holds. Obsidian hides %% comments %% in reading view.
"""
import json, re

OUT = "/home/claude/restructure/out"
N = {k: f"{OUT}/{v}.md" for k, v in {
    "m": "01 Morning - Shacharit and Lauds", "a": "02 Afternoon - Mincha and Midday Prayer",
    "e": "03 Evening - Maariv and Vespers", "n": "04 Night - Bedtime Shema and Compline"}.items()}
T = {k: open(p, encoding="utf-8").read() for k, p in N.items()}
V = json.load(open("/home/claude/restructure/overses.json", encoding="utf-8"))
NRSV = "> [!nrsv]- English (NRSV)\n> *Paste from your NRSV.*\n"


def when(key, heading, flag):
    h = re.escape(heading)
    m = re.search(rf"^(#+ {h}[^\n]*)\n", T[key], re.M)
    assert m, (key, heading)
    T[key] = T[key][:m.end()] + f"%% when: {flag} %%\n" + T[key][m.end():]


def rep(key, a, b, count=1):
    assert T[key].count(a) == count, (key, a[:60], T[key].count(a))
    T[key] = T[key].replace(a, b)


def nrsv_before_music(key, heading):
    """Put an NRSV slot at the end of the section's text, before its first music box."""
    s = T[key]
    m = re.search(rf"^#+ {re.escape(heading)}[^\n]*\n", s, re.M); assert m, heading
    nxt = re.search(r"^#{1,4} ", s[m.end():], re.M)
    end = m.end() + (nxt.start() if nxt else len(s) - m.end())
    body = s[m.end():end]
    i = body.find("> [!music]")
    i = len(body.rstrip("\n-\n")) if i < 0 else i
    body = body[:i].rstrip("\n") + "\n\n" + NRSV + "\n" + body[i:]
    T[key] = s[:m.end()] + body + s[end:]


def row(heb, eng):
    return f"| {heb[0]}<br>*{heb[1]}* | {eng} |"


# ------------------------------------------------------------------ Morning
when("m", "Gloria (Shabbat, Sundays and feasts)", "gloria")
when("m", "The Apostles' Creed (full days, Sundays)", "creed")

INV = [  # flag, season label, Latin, my English, score slug or None
    ("inv-adv1", "Advent, to 16 December", "Regem venturum Dominum, venite, adoremus.", "The Lord, the King who is to come: come, let us adore him.", None),
    ("inv-adv2", "Advent, 17 to 24 December", "Prope est iam Dominus: venite, adoremus.", "The Lord is now close at hand: come, let us adore him.", "inv-prope-est"),
    ("inv-xmas", "Christmas, to 5 January", "Christus natus est nobis: venite, adoremus.", "Christ is born for us: come, let us adore him.", "inv-christus-natus"),
    ("inv-epiph", "Epiphany to the Baptism of the Lord", "Christus apparuit nobis: venite, adoremus.", "Christ has appeared to us: come, let us adore him.", "inv-christus-apparuit"),
    ("inv-lent", "Lent", "Christum Dominum, pro nobis tentatum et passum, venite, adoremus.", "Christ the Lord, tempted and suffering for us: come, let us adore him.", None),
    ("inv-hw", "Holy Week and the Triduum", "Christum Dominum, pro nobis passum, venite, adoremus.", "Christ the Lord, who suffered for us: come, let us adore him.", None),
    ("inv-easter", "Easter", "Surrexit Dominus vere, alleluia.", "The Lord is risen indeed, alleluia.", None),
    ("inv-pent", "Pentecost", "Alleluia, Spiritus Domini replevit orbem terrarum: venite, adoremus, alleluia.", "Alleluia, the Spirit of the Lord has filled the whole world: come, let us adore him, alleluia.", None),
    ("inv-otsun", "Sundays and solemnities in Ordinary Time", "Populus Domini et oves pascuae eius: venite, adoremus.", "We are the Lord's people, the sheep of his pasture: come, let us adore him (Ps 95:7).", "inv-populus-domini"),
    ("inv-otwk", "Weekdays in Ordinary Time", "Dominum, qui fecit nos, venite, adoremus.", "The Lord who made us: come, let us adore him (Ps 95:6).", "inv-dominum-qui-fecit"),
]
blocks = ["### Invitatory antiphon", "*Say the antiphon before Psalm 95, and again after it (and after each section, if you sing it).*", "", "*Antiphons: the seasonal invitatories of the Roman Office, in Latin; English my translation. In Ordinary Time the breviary varies the antiphon by week and day; the two here are the traditional Sunday and weekday ones. If Collins gives a different one, use it.*", ""]
for flag, label, la, en, slug in INV:
    blocks += [f"#### {label}", f"%% when: {flag} %%", f"*{la}*", "", en, ""]
    if slug:
        blocks += [f"> [!music]- Sung: {la.split(':')[0].split(',')[0]} (Latin)", f"> ![[{slug}.png]]",
                   "> *Score:* Liber nocturnalis (1930), via GregoBase." if slug != "inv-christus-apparuit" else "> *Score:* Liber Usualis (1961), p. 368, via GregoBase.", ""]
rep("m", "*Antiphon (Advent):* The Lord, the King who is to come: come, let us adore him.\n",
    "*With the invitatory antiphon above.*\n")
# the antiphon block goes after the psalm's notes and music, as a subsection of Psalm 95
rep("m", "### Psalm 95 – Venite\n", "\n".join(blocks) + "\n### Psalm 95 – Venite\n")
rep("m", "Repeat the antiphon as marked.\n", "Repeat the antiphon as marked. The Venite is in mode 2, so the 17–24 December antiphon fits it too; in other seasons say the psalm, or sing the antiphon alone.\n")
rep("m", "> [!music]- Sung: Venite with Advent invitatory (Latin, mode 2)", "> [!music]- Sung: Venite with the Advent invitatory (Latin, mode 2)")
nrsv_before_music("m", "Psalm 95 – Venite")
nrsv_before_music("m", "Psalm 150 ◆")
rep("m", "and to guide our feet into the way of peace.\n", "and to guide our feet into the way of peace.\n\n" + NRSV)

# ------------------------------------------------------------------ Afternoon
when("a", "Prayer for the Restoration of Zion (optional)", "zion")
nrsv_before_music("a", "Ashrei ◆")
nrsv_before_music("a", "Example: א Aleph (Ps 119:1–8)")

# ------------------------------------------------------------------ Evening
nrsv_before_music("e", "Psalm 141 – The evening offering ◆")
nrsv_before_music("e", "Psalm 121")
rep("e", "as he spoke to our fathers, to Abraham and to his seed for ever.\n", "as he spoke to our fathers, to Abraham and to his seed for ever.\n\n" + NRSV)
O = [  # flag, title, Latin, my English, Hebrew verse ref, score
    ("o1", "17 December: O Sapientia", "O Sapientia, quae ex ore Altissimi prodiisti, attingens a fine usque ad finem, fortiter suaviterque disponens omnia: veni ad docendum nos viam prudentiae.",
     "O Wisdom, who came forth from the mouth of the Most High, reaching from end to end and ordering all things mightily and gently: come, and teach us the way of prudence.", "Isaiah 11:2", "o-sapientia"),
    ("o2", "18 December: O Adonai", "O Adonai, et Dux domus Israel, qui Moysi in igne flammae rubi apparuisti, et ei in Sina legem dedisti: veni ad redimendum nos in brachio extento.",
     "O Adonai, leader of the house of Israel, who appeared to Moses in the flame of the burning bush and gave him the law on Sinai: come, and redeem us with outstretched arm.", "Isaiah 33:22", "o-adonai"),
    ("o3", "19 December: O Radix Iesse", "O Radix Iesse, qui stas in signum populorum, super quem continebunt reges os suum, quem gentes deprecabuntur: veni ad liberandum nos, iam noli tardare.",
     "O Root of Jesse, who stand as a sign for the peoples, before whom kings shall shut their mouths, to whom the nations shall pray: come, and set us free; delay no longer.", "Isaiah 11:10", "o-radix"),
    ("o4", "20 December: O Clavis David", "O Clavis David, et sceptrum domus Israel; qui aperis, et nemo claudit; claudis, et nemo aperit: veni, et educ vinctum de domo carceris, sedentem in tenebris et umbra mortis.",
     "O Key of David and sceptre of the house of Israel, who open and no one shuts, who shut and no one opens: come, and lead the prisoner out of the prison house, who sits in darkness and the shadow of death.", "Isaiah 22:22", "o-clavis"),
    ("o5", "21 December: O Oriens", "O Oriens, splendor lucis aeternae, et sol iustitiae: veni, et illumina sedentes in tenebris et umbra mortis.",
     "O Dayspring, splendour of eternal light and sun of justice: come, and give light to those who sit in darkness and the shadow of death.", "Malachi 3:20", "o-oriens"),
    ("o6", "22 December: O Rex Gentium", "O Rex gentium, et desideratus earum, lapisque angularis, qui facis utraque unum: veni, et salva hominem, quem de limo formasti.",
     "O King of the nations and their desire, the cornerstone who makes the two one: come, and save the human being you formed from the dust.", "Jeremiah 10:7", "o-rex-gentium"),
    ("o7", "23 December: O Emmanuel", "O Emmanuel, Rex et legifer noster, exspectatio gentium, et Salvator earum: veni ad salvandum nos, Domine, Deus noster.",
     "O Emmanuel, our King and lawgiver, the hope of the nations and their Saviour: come, and save us, Lord our God.", "Isaiah 7:14", "o-emmanuel"),
]
ob = ["### The O antiphons (17–23 December) ◆", "%% when: oant %%",
      "*From 17 to 23 December the Magnificat takes the day's O antiphon, before and after the canticle, in place of the usual one. Each names the Messiah by a title from the Hebrew Bible; the verse it draws on is given in Hebrew. Latin: the Roman Office (Liber Usualis, 1961, pp. 340–342); English my translation.*", ""]
for flag, title, la, en, ref, slug in O:
    heb = V[ref]
    ob += [f"#### {title}", f"%% when: {flag} %%", f"*{la}*", "", en, "",
           "| עברית | |", "| --- | --- |", row(heb, f"{ref.replace('Malachi 3:20', 'Malachi 3:20 (4:2 in English Bibles)')}"), "",
           NRSV, f"> [!music]- Sung: {title.split(': ')[1]} (Latin, mode 2)", f"> ![[{slug}.png]]",
           "> *Score:* Liber Usualis (1961), via GregoBase. Sing it before the Magnificat, and again after the Glory be.", ""]
rep("e", "## 6. Magnificat", "\n".join(ob) + "\n## 6. Magnificat")

# ------------------------------------------------------------------ Night
when("n", "Saturday night: Psalm 4:9 and Psalm 134", "sat")
nrsv_before_music("n", "Every night: Psalm 91 ◆")
nrsv_before_music("n", "Saturday night: Psalm 4:9 and Psalm 134")
rep("n", "and the glory of your people Israel.\n", "and the glory of your people Israel.\n\n" + NRSV)
# Marian antiphons: one subsection each, shown in its season
rep("n", "**Salve Regina** *(from Trinity Sunday to Advent, and as an alternative any time)*\n",
    "### Salve Regina\n%% when: salve %%\n*From after Pentecost to Advent.*\n")
rep("n", "**In Hebrew** *(the Saint James Vicariate's Hebrew Rosary; my English from the Hebrew)*\n",
    "#### Salve Regina in Hebrew\n*(the Saint James Vicariate's Hebrew Rosary; my English from the Hebrew)*\n")
rep("n", "**Alma Redemptoris Mater** *(Advent to the Presentation, 2 February: the current season)*\n",
    "### Alma Redemptoris Mater\n%% when: alma %%\n*From Advent to the Presentation (2 February).*\n")
MAR = """### Ave Regina Caelorum
%% when: avereg %%
*From the night of the Presentation (2 February) to Holy Week.*

Ave, Regina caelorum, ave, Domina angelorum:
salve, radix, salve, porta, ex qua mundo lux est orta.
Gaude, Virgo gloriosa, super omnes speciosa;
vale, o valde decora, et pro nobis Christum exora.

*Hail, Queen of heaven; hail, Lady of the angels. Hail, root; hail, gate, from which the light rose on the world. Rejoice, glorious Virgin, lovely above all; farewell, most beautiful, and pray to Christ for us. (My translation.)*

> [!music]- Sung: Ave Regina caelorum (simple tone, mode 6)
> ![[ave-regina-caelorum-simple.png]]
> *Score:* Liber Usualis (1961), p. 278, via GregoBase.

### Regina Caeli
%% when: reginacaeli %%
*Eastertide, from Easter night to Pentecost.*

Regina caeli, laetare, alleluia:
quia quem meruisti portare, alleluia,
resurrexit, sicut dixit, alleluia.
Ora pro nobis Deum, alleluia.

*Queen of heaven, rejoice, alleluia: for he whom you were worthy to bear, alleluia, has risen as he said, alleluia. Pray to God for us, alleluia. (My translation.)*

> [!music]- Sung: Regina caeli (simple tone, mode 6)
> ![[regina-caeli-simple.png]]
> *Score:* Liber Usualis (1961), p. 278, via GregoBase.

"""
rep("n", "## 11. Hamapil", MAR + "---\n\n## 11. Hamapil")
# The rubric under the heading said which antiphon by season; keep a line for Obsidian readers
rep("n", "## 10. Marian antiphon (optional; pray it with your husband)\n",
    "## 10. Marian antiphon (optional; pray it with your husband)\n*One antiphon for each season; the app shows tonight's.*\n\n")

for k, p in N.items():
    open(p, "w", encoding="utf-8").write(re.sub(r"\n{3,}", "\n\n", T[k]))
print("done")
