import sys,re,os
sys.argv=["x"]
from chant import load_gabc, render_png, OUT
def body(i):
    b,meta=load_gabc(str(i)); b=re.sub(r"\s*<eu>.*?</eu>\([^)]*\)\s*\(::\)","",b,flags=re.S); b=re.sub(r"\s*E\s*\([^)]*\)\s*u\s*\([^)]*\)\s*o\s*\([^)]*\)\s*u\s*\([^)]*\)\s*a\s*\([^)]*\)\s*e\.?\s*\([^)]*\)","",b)
    return b,meta
jobs={"o-sapientia":[2169],"o-adonai":[2596],"o-radix":[2203],"o-clavis":[2877],"o-oriens":[2371],"o-rex-gentium":[2133],"o-emmanuel":[2483],
"ave-regina-caelorum-simple":[2153],"regina-caeli-simple":[2290],
"inv-prope-est":[19249],"inv-christus-natus":[19251],"inv-christus-apparuit":[13372],"inv-populus-domini":[19234],"inv-dominum-qui-fecit":[18815]}
for slug,ids in jobs.items():
    parts=[body(i) for i in ids]; b="\n".join(p[0] for p in parts); meta=parts[0][1]
    mode=meta.get("mode"); mode=None if mode in (None,"None","p") else mode
    open(os.path.join(OUT,"source",slug+".gabc"),"w").write(f"% GregoBase {meta.get('url')} (CC0)\n%%\n"+b)
    render_png(b,mode,os.path.join(OUT,slug+".png")); print(slug, "E u o u a e" in re.sub(r"\([^)]*\)","",b))
