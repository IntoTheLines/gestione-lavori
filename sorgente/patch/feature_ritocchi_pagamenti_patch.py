# Pagamenti: mesi più vicini a oggi in alto, colori dei mesi accesi (anche nel PDF), PDF "Scadenza pagamento";
# Lista lavori: colonna N° preventivo a sinistra di Lavoro (e "Prev." sulle schede).
import sys
R=[
 # ordine: mese corrente, poi i prossimi in avanti, poi quelli passati all'indietro, "Senza data" in fondo
 ('const ks=[...by.keys()].sort((a,b)=>!a?1:!b?-1:b.localeCompare(a));',
  'const cm=today().slice(0,7),rk=k=>!k?[3,""]:k===cm?[0,""]:k>cm?[1,k]:[2,String(999999-+k.replace("-",""))];\n  const ks=[...by.keys()].sort((a,b)=>{const x=rk(a),y=rk(b);return x[0]-y[0]||x[1].localeCompare(y[1])});'),
 ('const MCOL=["#8fa8c8","#a99bc9","#8fbfa8","#b3c48c","#cdb98f","#d6a690","#c99aa6","#d2b27c","#9db8b0","#c3a184","#9ba0c6","#8fb3c4"]; // gen…dic, toni tenui',
  'const MCOL=["#2563eb","#db2777","#16a34a","#9333ea","#ca8a04","#0891b2","#dc2626","#0d9488","#ea580c","#4f46e5","#65a30d","#be123c"]; // gen…dic, un colore acceso per mese'),
 ('style="--mc:${col};--mb:${col}2e"','style="--mc:${col};--mb:${col}24"'),
 ('.pgh b{font-size:15px}','.pgh b{font-size:15px;color:var(--mc)}'),
 # PDF: fascia del mese più colorata, titolo nel colore del mese
 ('${rgb(col,.72)} rg ${M}','${rgb(col,.62)} rg ${M}'),
 ('?[{t:"Cliente",w:100,k:"cli"},{t:"Lavoro",w:150},{t:"N° preventivo",w:67},{t:"Consegna",w:62},{t:"Scadenza",w:62},{t:"Importo",w:74,r:1}]',
  '?[{t:"Cliente",w:95,k:"cli"},{t:"Lavoro",w:130},{t:"N° preventivo",w:66},{t:"Consegna",w:57},{t:"Scadenza pagamento",w:95},{t:"Importo",w:72,r:1}]'),
 (':[{t:"Lavoro",w:190},{t:"N° preventivo",w:78},{t:"Consegna",w:72},{t:"Scadenza",w:72},{t:"Importo",w:103,r:1}];',
  ':[{t:"Lavoro",w:175},{t:"N° preventivo",w:75},{t:"Consegna",w:70},{t:"Scadenza pagamento",w:100},{t:"Importo",w:95,r:1}];'),
 ('else if(k.t==="Scadenza"){','else if(k.t==="Scadenza pagamento"){'),
 # Lista lavori
 ('const head=`<tr><th data-k="descrizione">Lavoro','const head=`<tr><th data-k="prev">N° prev.${arrow("prev")}</th><th data-k="descrizione">Lavoro'),
 ('style="box-shadow:inset 3px 0 ${COL[g.i]}"><td><b>${esc(j.descrizione)}</b>','style="box-shadow:inset 3px 0 ${COL[g.i]}"><td>${esc(j.numPreventivo||"")}</td><td><b>${esc(j.descrizione)}</b>'),
 ('const val={cliente:','const val={prev:j=>(j.numPreventivo||"￿").toLowerCase(),cliente:'),
 ('.grp th:nth-child(1){width:21%}.grp th:nth-child(2){width:13%}.grp th:nth-child(3){width:10%}.grp th:nth-child(4){width:13%}.grp th:nth-child(5){width:9%}.grp th:nth-child(6){width:11%}.grp th:nth-child(7){width:12%}',
  '.grp th:nth-child(1){width:8%}.grp th:nth-child(2){width:19%}.grp th:nth-child(3){width:12%}.grp th:nth-child(4){width:9%}.grp th:nth-child(5){width:12%}.grp th:nth-child(6){width:9%}.grp th:nth-child(7){width:10%}.grp th:nth-child(8){width:11%}'),
]
CARD=('<div class="ct">${esc(j.descrizione)}</div>','<div class="ct">${j.numPreventivo?`<span class="hint" style="font-weight:400">Prev. ${esc(j.numPreventivo)} · </span>`:""}${esc(j.descrizione)}</div>')
for f in sys.argv[1:]:
    s=open(f,encoding="utf-8").read()
    for a,b in R:
        assert s.count(a)==1,(f,a[:70]); s=s.replace(a,b)
    assert s.count(CARD[0])==2,f; s=s.replace(*CARD)
    open(f,"w",encoding="utf-8").write(s); print("ok",f)
