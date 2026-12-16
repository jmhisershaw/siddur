import sys
R=[
('const antiphon=(d>=advThis||d<=mk(y,2,2))?"Alma Redemptoris Mater":"Salve Regina";',
 'const antiphon=(d>=advThis||d<=mk(y,2,2))?"Alma Redemptoris Mater":d<E?"Ave Regina Caelorum":d<=add(pent,1)?"Regina Caeli":"Salve Regina"; // seasonal Marian antiphon (the night hour asks for the next day)'),
('{f:"n",s:"10. Marian antiphon (optional; pray it with your husband)"}','{f:"n",s:Cn.antiphon}'),
('  E.items.push(it("Reading, Magnificat, intercessions, Our Father",{f:"e",s:"6. Magnificat – Song of Mary (Luke 1:46–55) ◆"}));',
 '  E.items.push(it("Reading, Magnificat, intercessions, Our Father",{f:"e",s:"6. Magnificat – Song of Mary (Luke 1:46–55) ◆"}));\n  {const OA=["O Sapientia","O Adonai","O Radix Iesse","O Clavis David","O Oriens","O Rex Gentium","O Emmanuel"],mo=d.getUTCMonth()+1,dd=d.getUTCDate(); if(mo===12&&dd>=17&&dd<=23) E.items.push(it("O antiphon at the Magnificat: "+OA[dd-17],{k:"add",f:"e",s:dd+" December: "+OA[dd-17]}));}'),
]
for path in sys.argv[1:]:
    t=open(path,encoding="utf-8").read()
    for a,b in R:
        assert t.count(a)==1,(path,a[:60]); t=t.replace(a,b)
    open(path,"w",encoding="utf-8").write(t); print("patched",path)
