# Campo "N° preventivo" nella scheda lavoro; in Pagamenti, PDF ed Excel al posto del N° fattura.
# Uso: python3 feature_preventivo_patch.py file...
import sys
R=[
 ('<label>N° fattura<input id="jNum" placeholder="es. 12/2026"></label>',
  '<label>N° preventivo<input id="jPrev" placeholder="es. 25/2026"></label>\n      <label>N° fattura<input id="jNum" placeholder="es. 12/2026"></label>'),
 ('$("#jNum").value=j?.numFattura||"";','$("#jNum").value=j?.numFattura||"";$("#jPrev").value=j?.numPreventivo||"";'),
 ('numFattura:$("#jNum").value.trim(),','numFattura:$("#jNum").value.trim(),numPreventivo:$("#jPrev").value.trim(),'),
 # ricerca nei lavori
 ('if(q&&!(j.descrizione+" "+cliName(j.cliente)+" "+(j.note||"")+" "+(j.numFattura||"")).toLowerCase()','if(q&&!(j.descrizione+" "+cliName(j.cliente)+" "+(j.note||"")+" "+(j.numFattura||"")+" "+(j.numPreventivo||"")).toLowerCase()'),
 # Pagamenti
 ('return !q||(j.descrizione+" "+cliName(j.cliente)+" "+(j.numFattura||"")+" "+(j.note||""))','return !q||(j.descrizione+" "+cliName(j.cliente)+" "+(j.numPreventivo||"")+" "+(j.numFattura||"")+" "+(j.note||""))'),
 ('<th class="pc"></th><th>Lavoro</th><th>N° fattura</th>','<th class="pc"></th><th>Lavoro</th><th>N° preventivo</th>'),
 ('</div></td><td>${esc(j.numFattura||"")}</td><td>${dt(j)}</td>','</div></td><td>${esc(j.numPreventivo||"")}</td><td>${dt(j)}</td>'),
 # PDF
 ('{t:"Cliente",w:105,k:"cli"},{t:"N° fattura",w:62}','{t:"Cliente",w:100,k:"cli"},{t:"N° preventivo",w:67}'),
 ('[{t:"Lavoro",w:190},{t:"N° fattura",w:78}','[{t:"Lavoro",w:190},{t:"N° preventivo",w:78}'),
 ('else if(k.t==="N° fattura")T(x,y,j.numFattura||"-",fz);','else if(k.t==="N° preventivo")T(x,y,j.numPreventivo||"-",fz);'),
 # Excel
 ('["Mese pagamento","Lavoro","Cliente","N° fattura",','["Mese pagamento","Lavoro","Cliente","N° preventivo",'),
 ('q(cliName(j.cliente)),q(j.numFattura||""),j.consegna','q(cliName(j.cliente)),q(j.numPreventivo||""),j.consegna'),
]
# telefono: la colonna è nascosta, il preventivo va sotto il cliente
R2=[('<div class="hint">${esc(cliName(j.cliente))}</div></td><td>${esc(j.numPreventivo||"")}</td>',
     '<div class="hint">${esc(cliName(j.cliente))}</div>${j.numPreventivo?`<div class="hint pvm">Prev. ${esc(j.numPreventivo)}</div>`:""}</td><td>${esc(j.numPreventivo||"")}</td>'),
    ('.pck{width:19px;','.pvm{display:none}@media (max-width:900px){.pvm{display:block}}\n.pck{width:19px;')]
for f in sys.argv[1:]:
    s=open(f,encoding="utf-8").read()
    for a,b in R+R2:
        assert s.count(a)==1,(f,a[:70]); s=s.replace(a,b)
    open(f,"w",encoding="utf-8").write(s); print("ok",f)

# Colonna "Consegna" in Pagamenti (sul telefono va sotto il cliente)
R3=[('<th>N° preventivo</th><th>Pagamento</th>','<th>N° preventivo</th><th>Consegna</th><th>Pagamento</th>'),
 ('<td>${esc(j.numPreventivo||"")}</td><td>${dt(j)}</td>','<td>${esc(j.numPreventivo||"")}</td><td>${j.consegna?fmtD(j.consegna):\'<span class="hint">—</span>\'}</td><td>${dt(j)}</td>'),
 ('${j.numPreventivo?`<div class="hint pvm">Prev. ${esc(j.numPreventivo)}</div>`:""}</td>','${j.numPreventivo?`<div class="hint pvm">Prev. ${esc(j.numPreventivo)}</div>`:""}${j.consegna?`<div class="hint pvm">Consegna ${fmtD(j.consegna)}</div>`:""}</td>'),
 ('.pgrp th:nth-child(3){width:15%}.pgrp th:nth-child(4){width:17%}.pgrp th:nth-child(5){width:13%}.pgrp th:nth-child(6){width:14%}',
  '.pgrp th:nth-child(3){width:13%}.pgrp th:nth-child(4){width:12%}.pgrp th:nth-child(5){width:15%}.pgrp th:nth-child(6){width:12%}.pgrp th:nth-child(7){width:13%}'),
 ('.pgrp th:nth-child(3),.pgrp td:nth-child(3),.pgrp th:nth-child(5),.pgrp td:nth-child(5){display:none}',
  '.pgrp th:nth-child(3),.pgrp td:nth-child(3),.pgrp th:nth-child(4),.pgrp td:nth-child(4),.pgrp th:nth-child(6),.pgrp td:nth-child(6){display:none}'),
 ('.pgrp th:nth-child(4){width:28%}.pgrp th:nth-child(6){width:30%}','.pgrp th:nth-child(5){width:28%}.pgrp th:nth-child(7){width:30%}')]
if __name__=="__main__":
    for f in sys.argv[1:]:
        s=open(f,encoding="utf-8").read()
        for a,b in R3:
            assert s.count(a)==1,(f,a[:70]); s=s.replace(a,b)
        open(f,"w",encoding="utf-8").write(s); print("ok consegna",f)

# PDF: prima il cliente poi il lavoro; "Pagato il" diventa "Pagamento" (applicato a mano dopo R3)
R4=[('?[{t:"Lavoro",w:150},{t:"Cliente",w:100,k:"cli"},','?[{t:"Cliente",w:100,k:"cli"},{t:"Lavoro",w:150},'),
 ('{t:"Pagato il",w:62}','{t:"Pagamento",w:62}'),('{t:"Pagato il",w:72}','{t:"Pagamento",w:72}'),
 ('else if(k.t==="Pagato il")','else if(k.t==="Pagamento")')]
