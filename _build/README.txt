Build tooling for the Siddur and Office
=======================================

chant/  Latin chant scores (PNG staff images in ../Music, sources in ../Music/source)
  chant.py         Render a GregoBase chant id or a .gabc file to a PNG staff:
                   python3 chant.py <slug> <gregobase-id | file.gabc>
                   Needs: LuaLaTeX with gregoriotex (TeX Live "texlive-music"), fonts-texgyre,
                   poppler-utils (pdftocairo), Python Pillow.
                   GregoBase data (CC0): download https://gregobase.selapa.net/downloads/gregobase.json.gz
                   and convert to gb/chants.pkl (a dict of chant id -> chant record).
  tone.py          Latin syllables and accents; simple tone 8G setter (used for the Benedictus).
  ptone.py         Any Vatican psalm tone (1-8, peregrinus) applied to a pointed Latin text.
  build_psalms.py  Every psalm in the book: which Vulgate psalm, verses, tone, ending and antiphon.
                   Pointed Vulgate texts: clone https://github.com/bbloomf/jgabc (public domain),
                   used for its psalms/ folder only.
  benedictus.txt   Pointed Latin text of the Benedictus.

app/    The phone/desktop web app (a private claude.ai artifact)
  index.html       The app page.
  build.py         Builds app/site/ from the vault: book.json (all notes, embeds resolved,
                   short-form flags), engine.js (the calendar engine from the siddur-today
                   plugin, unchanged) and resized copies of ../Music/*.png.
                   python3 app/build.py   (needs Python markdown and Pillow)
                   Then republish app/site/ to the artifact.

Generated files (app/site/, gb/, jgabc/) are not kept here.

psalter/  The Lauds and Vespers psalter (../17 Psalter.md)
  psalter.py       The four weeks (Liturgy Office of England and Wales table), Hebrew from Sefaria's
                   "Tanach with Nikkud" (public domain), empty slots for Collins antiphons and NRSV.
                   python3 psalter.py   (needs internet access to sefaria.org)
  translit.py      Transliteration in the book's style (98.7% word agreement with the book's own lines).
