import sys
R=[
('{f:"m",s:"I. On waking"}','{f:"m",s:"Before the Office: on waking"}'),
('M.items.push(it("Invitatory: Psalm 95, then Psalm 150",{f:"m",s:"II. The invitatory (the shared hinge) ◆"}));',
 'M.items.push(it("Introduction and invitatory: Psalm 95",{f:"m",s:"1. Introduction and invitatory ◆"}));'),
('M.items.push(it("The Shema and its blessings",{f:"sh"}));',
 'M.items.push(it("Psalmody of the day (short form: Psalm 150)",{f:"m",s:"3. Psalmody"}));\n  M.items.push(it("The Shema and its blessings",{f:"m",s:"4. The word: the Shema and its blessings"}));'),
('M.items.push(it("The Amidah",{f:"am"}), ...amidahIns(J,"shacharit","shacharit"));',
 'M.items.push(it("The Amidah (once a day)",{f:"am"}), ...amidahIns(J,"shacharit","shacharit"));'),
('M.items.push(it("The word, then the Benedictus",{f:"m",s:"VII. Benedictus – Song of Zechariah (Luke 1:68–79) ◆"}));',
 'M.items.push(it("Reading and responsory, then the Benedictus",{f:"m",s:"7. Benedictus – Song of Zechariah (Luke 1:68–79) ◆"}));'),
('{k:"add",f:"m",s:"VII-b. The Apostles\' Creed (full days, Sundays)"}','{k:"add",f:"m",s:"The Apostles\' Creed (full days, Sundays)"}'),
('M.items.push(it("Intercessions, Our Father and its closing line, blessing",{f:"m",s:"IX. Our Father"}));',
 'M.items.push(it("Intercessions, Our Father, concluding prayer and dismissal",{f:"m",s:"8. Intercessions ◆"}));'),
('A.items.push(it("Ashrei (Psalm 145)",{f:"a",s:"2. Ashrei ◆"}));','A.items.push(it("Introduction; psalmody: Ashrei (Psalm 145)",{f:"a",s:"3. Psalmody"}));'),
('  A.items.push(it("The Amidah",{f:"am"}), ...amidahIns(J,"mincha","mincha"));\n',''),
('A.items.push(it("Avinu Malkeinu after the Amidah",{k:"add"','A.items.push(it("Avinu Malkeinu",{k:"add"'),
('{k:zion?"add":"",f:"a",s:"4-b. Prayer for the Restoration of Zion (optional)",opt:!zion}','{k:zion?"add":"",f:"a",s:"Prayer for the Restoration of Zion (optional)",opt:!zion}'),
('A.items.push(it("Short reading and prayer; Aleinu",{f:"a",s:"5. Short reading and prayer ◆"}));','A.items.push(it("Reading and concluding prayer",{f:"a",s:"4. Reading and concluding prayer ◆"}));'),
('E.items.push(it("Lucernarium, Phos Hilaron, Psalm 141, Psalm 121",{f:"e",s:"1. Lighting the lamp (Lucernarium) ◆"}));',
 'E.items.push(it("The lamp, introduction, Phos Hilaron",{f:"e",s:"1. Introduction and the lamp ◆"}));\n  E.items.push(it("Psalmody: Psalm 141, then the psalms of the day",{f:"e",s:"3. Psalmody"}));'),
('{f:"e",s:"4. The Shema and its evening blessings"}','{f:"e",s:"4. The word: the Shema and its evening blessings"}'),
('  E.items.push(it("The Amidah (full form)",{f:"am"}), ...amidahIns(Jn,"shacharit","maariv"));\n',''),
('E.items.push(it("Magnificat, intercessions, Our Father",{f:"e",s:"7. Magnificat – Song of Mary (Luke 1:46–55) ◆"}));',
 'E.items.push(it("Reading, Magnificat, intercessions, Our Father",{f:"e",s:"6. Magnificat – Song of Mary (Luke 1:46–55) ◆"}));'),
('{f:"e",s:"11. Blessing the children"}','{f:"e",s:"After the Office: blessing the children"}'),
('N.items.push(it("Forgiving and being forgiven; examination",{f:"n",s:"2. Forgiving and being forgiven ◆"}));',
 'N.items.push(it("With your daughter: the angels, guardian angel",{f:"n",s:"Before the Office: with your daughter ◆",opt:1}));\n  N.items.push(it("Examination: forgiving and being forgiven",{f:"n",s:"2. Examination of conscience ◆"}));'),
('N.items.push(it(sat?"Psalm 4:9 and Psalm 134 (Saturday night)":"Psalm 91",{f:"n",s:sat?"Saturday night: Psalm 4:9 and Psalm 134":"Every night: Psalm 91 ◆"}));',
 'const NPS=["Psalm 91","Psalm 86","Psalm 143","Psalms 31 and 130","Psalm 16","Psalm 88","Psalms 4 and 134"],NDAY=["Sunday (after Evening Prayer II)","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday (after Evening Prayer I)"];\n  N.items.push(it("Psalmody: "+NPS[J.wd]+(J.wd?", and Psalm 91":""),{f:"pt",s:NDAY[J.wd]}));'),
('N.items.push(it("The Shema, responsory, Nunc Dimittis",{f:"n",s:"4. The Shema ◆"}));','N.items.push(it("The Shema, reading, responsory, Nunc Dimittis",{f:"n",s:"5. The word: the Shema ◆"}));'),
('{f:"n",s:"Marian antiphon (optional; pray it with your wife)"}','{f:"n",s:"10. Marian antiphon (optional; pray it with your husband)"}'),
('{f:"n",s:"10. Hamapil – the last words before sleep ◆"}','{f:"n",s:"11. Hamapil – the last words before sleep ◆"}'),
('fo:"16 Fast Days and the Omer"};','fo:"16 Fast Days and the Omer",pt:"17 Psalter"};'),
]
src,dst=sys.argv[1:]
t=open(src,encoding="utf-8").read()
for a,b in R:
    n=t.count(a); assert n==1,(n,a[:70]); t=t.replace(a,b)
open(dst,"w",encoding="utf-8").write(t); print("patched",dst)
