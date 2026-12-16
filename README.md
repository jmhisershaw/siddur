# Siddur and Office

A personal and family prayer book for a Jewish Catholic household. It prays the Jewish daily services and the Church's Divine Office as one life of prayer, four hours a day, with Hebrew and English side by side.

It's kept as an Obsidian vault, synced between devices with Obsidian Sync, versioned here on GitHub, and published as a private web app for phone and desktop.

## What's in it

| Note | Contents |
| --- | --- |
| `00 Index and Principles` | Contents, the principles of the book, the hours at a glance, timings, working method |
| `01 Morning – Shacharit and Lauds` | On waking, invitatory, psalms of praise, Shema, Amidah, the word, Benedictus, intercessions |
| `02 Afternoon – Mincha and Midday Prayer` | Ashrei, Psalm 119, Amidah, short reading, Aleinu |
| `03 Evening – Maariv and Vespers` | Lucernarium, Psalm 141, the evening Shema, Amidah, Magnificat, blessing the children |
| `04 Night – Bedtime Shema and Compline` | Forgiveness, examen, Psalm 91, Shema, Nunc Dimittis, Marian antiphon, Hamapil |
| `07`, `08`, `15` | The Amidah, the Shema and its blessings, the Shabbat and festival Amidah (embedded in the hours) |
| `09 Shabbat at Home` | Candles, Kabbalat Shabbat, Kiddush, blessing the children, Havdalah |
| `11 Psalm 119 by Letter` | All 22 letters, one a day at the afternoon hour |
| `12 The Rosary` | The Saint James Vicariate's order, in Hebrew |
| `13 Birkat HaMazon`, `14 Hallel`, `16 Fast Days and the Omer` | Grace after meals, Hallel, Avinu Malkeinu, Aneinu, the Omer count |
| `17 Psalter` | The Lauds and Vespers psalms and canticles of the four-week psalter, in Hebrew |
| `Today` | Opens the Today pane (the `siddur-today` plugin) |
| `Review.base` | Status of every text: Hebrew checked, sources, short forms |

Each hour has a full form and a short form, marked ◆; the short forms are the daily minimum.

The notes `05 Rule of Life`, `06 Calendar and Sources` and `10 Change Log` are kept outside this repository.

## Music

Every psalm, canticle and Latin prayer that can be sung has a collapsed **Sung** box with its staff, in `Music/`. The notation they're made from is in `Music/source/`.

- **Latin chant** comes from the Liber Usualis (1961), the Antiphonale Monasticum (1934) and other editions, through [GregoBase](https://gregobase.selapa.net/). The psalms and canticles are set to their psalm tones from the pointed Vulgate text.
- **Jewish melodies** have links to recordings on the [Zemirot Database](https://www.zemirotdatabase.org/) for now. Staffs will follow where an out-of-copyright printed source can be found.

## The Today plugin and the app

The `siddur-today` plugin, by Aaron, works out what to pray at each hour for a given day:
- the Jewish and Catholic calendars;
- the seasonal changes to the Amidah;
- fasts, the Omer and the Psalm 119 letter;
- sun times for St Andrews.

The web app is built from this vault and runs the plugin's calendar engine unchanged. It:
- opens to the current hour;
- lists the day's guidance, including that day's Lauds and Vespers psalms;
- has a short-form switch;
- shows the music boxes.

It's private to its owner, can be added to a phone's home screen, and can be installed as a Mac app from the Claude desktop app.

The app shows a snapshot of the vault. After editing the notes, rebuild it (see below).

## Building

Everything in `_build/` regenerates something from the notes. Generated output isn't kept in git.

| Folder | Builds | Needs |
| --- | --- | --- |
| `_build/app/` | The web app: `python3 _build/app/build.py` writes `_build/app/site/`, which is then published | Python 3, `markdown`, Pillow |
| `_build/chant/` | Chant staffs: `chant.py` for a single chant, `build_psalms.py` for every psalm in the book | LuaLaTeX with gregoriotex, poppler, Pillow; GregoBase data; the jgabc psalm texts |
| `_build/psalter/` | `17 Psalter.md`: `python3 _build/psalter/psalter.py` | Python 3, internet access to Sefaria |

`_build/README.txt` has the details.

## Sources and rights

- **Hebrew Bible:** Sefaria's *Tanach with Nikkud* (public domain).
- **Liturgical Hebrew:** Sefaria's *Siddur Ashkenaz* (Metsudah, 1981), checked word by word.
- **Catholic texts in Hebrew:** the Saint James Vicariate.
- **English:** the book's own translations. Latin texts are traditional.
- **Chant:** [GregoBase](https://gregobase.selapa.net/) data (CC0). The pointed Vulgate psalms and psalm tones come from [jgabc](https://github.com/bbloomf/jgabc) (public domain).
- **Psalter distribution:** the four-week psalter table of the Liturgy Office of England and Wales.
- **Not included:** copyrighted texts, namely modern English Bible translations, the Collins *Morning and Evening Prayer* antiphons and modern synagogue melodies. Psalms and canticles give a reference to read in your Bible; the Collins antiphons have empty slots to fill from your own copy.

## Working on it

Edit in Obsidian on any device; Obsidian Sync carries the changes. Commit from the Mac:

```bash
cd ~/Documents/"Family "/Siddur
git add -A && git commit -m "What changed" && git push
```

Git's own data lives outside the vault (`~/git/siddur.git`). The `.git` file in the vault only points there.
