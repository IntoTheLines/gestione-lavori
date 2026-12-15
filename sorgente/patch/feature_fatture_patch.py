# 1.10.0 - Fattura per più lavori: si spuntano i lavori (Pagamenti o Archivio) e con "🧾 Fattura" si danno
# N° fattura, data fattura e socio a tutti in una volta. I lavori con la stessa fattura sono raggruppati sotto
# una riga "🧾 Fattura N" (Pagamenti, Archivio, PDF); clic sulla riga = modifica la fattura di tutto il gruppo,
# spunta Pagato sulla riga = paga tutta la fattura. Excel: colonna N° fattura.
# Uso: python3 feature_fatture_patch.py file...  (dopo feature_soci_pagati_patch.py)
import sys
FGR_CSS=('tr.fgr td{background:#fff7ed;border-top:1px solid #fed7aa;font-size:13px;cursor:pointer}tr.fgr .fn{color:#9a3412;font-weight:700}'
 'tr.fgr:hover td{background:#ffedd5}.ayr th.pc,.ayr td.pc{width:40px;text-align:center;cursor:pointer;padding-left:6px;padding-right:6px}')
R=[
 ('#paySelInfo{font-weight:600}','#paySelInfo,#archSelInfo{font-weight:600}\n'+FGR_CSS),
 ('.ayr th:nth-child(1){width:40%}','.ayr th:nth-child(1){width:40px}.ayr th:nth-child(2){width:40%}'),
 ('.ayr th:nth-child(5),.ayr td:nth-child(5){display:none}','.ayr th:nth-child(6),.ayr td:nth-child(6){display:none}'),
 # barre
 ('<button class="b" id="payCsv">📊 Excel</button>','<button class="b" id="payFatt" title="Dai lo stesso N° fattura ai lavori spuntati">🧾 Fattura</button><button class="b" id="payCsv">📊 Excel</button>'),
 ('<button class="b" id="aOpenAll">Apri tutto</button><button class="b" id="aCloseAll">Chiudi tutto</button>\n',
  '<button class="b" id="aOpenAll">Apri tutto</button><button class="b" id="aCloseAll">Chiudi tutto</button>\n'
  '      <span id="archSelInfo" class="hint"></span><button class="b" id="archFatt" title="Dai lo stesso N° fattura ai lavori spuntati">🧾 Fattura ai selezionati</button><button class="b" id="archNone">☐ Nessuno</button>\n'),
 # finestra fattura
 ('<dialog id="dCli">',
  '<dialog id="dFatt">\n  <form method="dialog" id="formFatt">\n    <div class="dh">🧾 Fattura per più lavori</div>\n    <div class="db">\n'
  '      <div class="full" id="fattInfo"></div>\n'
  '      <label>N° fattura<input id="fNum" placeholder="es. 12/2026"></label>\n'
  '      <label>Data fattura<input type="date" id="fData"></label>\n'
  '      <label class="full" id="fSocL">Socio<select id="fSoc"></select></label>\n'
  '      <div class="full hint">Vale per tutti i lavori elencati. I campi lasciati vuoti non cambiano.</div>\n'
  '    </div>\n    <div class="df"><button type="button" class="b" onclick="this.closest(\'dialog\').close()">Annulla</button><div class="spacer"></div><button class="b p">Applica a tutti</button></div>\n'
  '  </form>\n</dialog>\n\n<dialog id="dCli">'),
 # helper + finestra (prima dell'archivio)
 ('/* ---------- Archivio (lavori consegnati e pagati) ---------- */\n',
  '/* ---------- Fattura unica per più lavori ---------- */\n'
  'const fattKey=j=>j.numFattura?(j.cliente||"")+"|"+j.numFattura:"";\n'
  'const fattSort=(a,b)=>{const x=fattKey(a),y=fattKey(b);return x===y?0:!x?1:!y?-1:x.localeCompare(y,"it",{numeric:true})};\n'
  'const fattHead=js=>{const j=js[0];return `🧾 <span class="fn">Fattura ${esc(j.numFattura)}</span>${j.dataFattura?` <span class="hint">del ${fmtD(j.dataFattura)}</span>`:""}${j.socio?` <span class="soc">${esc(j.socio)}</span>`:""} <span class="hint">· ${js.length} lavor${js.length===1?"o":"i"}</span>`};\n'
  'const fattGroups=js=>{const out=[];js.forEach(j=>{const k=fattKey(j),l=out[out.length-1];if(k&&l&&l.k===k)l.js.push(j);else out.push({k,js:[j]})});return out};\n'
  'let fattIds=[];\n'
  'function openFatt(ids){const js=db.lavori.filter(j=>ids.includes(j.id)&&utOf(j)===me);if(!js.length)return;fattIds=js.map(j=>j.id);\n'
  '  const one=a=>{const s=[...new Set(a)];return s.length===1?s[0]:""};\n'
  '  $("#fattInfo").innerHTML=`<b>${js.length} lavor${js.length===1?"o":"i"} · ${eur(js.reduce((s,j)=>s+impOf(j),0))}</b><div class="hint" style="max-height:90px;overflow:auto">${js.map(j=>esc(j.descrizione)+" · "+esc(cliName(j.cliente))).join("<br>")}</div>`;\n'
  '  $("#fNum").value=one(js.map(j=>j.numFattura||""));$("#fData").value=one(js.map(j=>j.dataFattura||""));\n'
  '  const cs=[...new Set(js.map(j=>j.cliente))],so=cs.length===1?cliSoci(cs[0]):[],cur=one(js.map(j=>j.socio||""));\n'
  '  $("#fSoc").innerHTML=\'<option value="">— non cambiare —</option>\'+so.map(s=>`<option>${esc(s)}</option>`).join("");$("#fSoc").value=so.includes(cur)?cur:"";\n'
  '  $("#fSocL").style.display=so.length?"":"none";$("#dFatt").showModal();$("#fNum").focus()}\n'
  '$("#formFatt").onsubmit=e=>{e.preventDefault();const n=$("#fNum").value.trim(),d=$("#fData").value,s=$("#fSoc").value;\n'
  '  db.lavori.filter(j=>fattIds.includes(j.id)&&utOf(j)===me).forEach(j=>{if(n)j.numFattura=n;if(d)j.dataFattura=d;if(s)j.socio=s;touch(j)});\n'
  '  save();$("#dFatt").close();render()};\n'
  '/* ---------- Archivio (lavori consegnati e pagati) ---------- */\n'
  'let archSel=new Set();\n'
  'function archRows(ys,scope){return fattGroups(ys).map(g=>{const own=g.js.filter(j=>utOf(j)===me),on=own.length&&own.every(j=>archSel.has(j.id));\n'
  '  return (g.k?`<tr class="fgr" data-ids="${g.js.map(j=>j.id).join(",")}" title="Clic per modificare la fattura di tutti questi lavori"><td class="pc">${own.length?`<input type="checkbox" class="pck"${on?" checked":""}>`:""}</td><td>${fattHead(g.js)}</td><td></td><td></td><td class="num"><b>${eur(g.js.reduce((s,j)=>s+impOf(j),0))}</b></td><td></td></tr>`:"")+\n'
  '  g.js.map(j=>`<tr class="row${archSel.has(j.id)?" sel":""}" data-id="${j.id}"><td class="pc">${utOf(j)===me?`<input type="checkbox" class="pck"${archSel.has(j.id)?" checked":""}>`:""}</td><td><b>${esc(j.descrizione)}</b>${j.socio&&!g.k?` <span class="soc">${esc(j.socio)}</span>`:""}${!scope?`<div class="owner">${avatar(utOf(j),1)} ${esc(userName(utOf(j)))}</div>`:""}</td><td>${fmtD(j.consegna)}</td>\n'
  '    <td>${j.dataPagamento?fmtD(j.dataPagamento):\'<span class="hint">—</span>\'}</td><td class="num">${j.omaggio?\'<span class="pill p3">🎁 Omaggio</span>\':eur(j.importo)}${j.numFattura&&!g.k?`<div class="hint">Fatt. ${esc(j.numFattura)}</div>`:""}</td><td><div class="note">${esc(j.note)}</div></td></tr>`).join("")}).join("")}\n'),
 ('<table><thead><tr><th>Lavoro</th><th>Consegna</th><th>Pagato il</th>','<table><thead><tr><th class="pc"></th><th>Lavoro</th><th>Consegna</th><th>Pagato il</th>'),
 ('ys.sort((a,b)=>(archYear(b).y','ys.sort((a,b)=>fattSort(a,b)||(archYear(b).y'),
 ('  w.querySelectorAll("tr.row").forEach(tr=>tr.onclick=()=>openJob(db.lavori.find(j=>j.id===tr.dataset.id)));\n}',
  '  w.querySelectorAll("tr.row").forEach(tr=>tr.onclick=e=>{const id=tr.dataset.id;\n'
  '    if(e.target.closest("td.pc")){if(tr.querySelector(".pck")){archSel.has(id)?archSel.delete(id):archSel.add(id);renderArchive()}return}\n'
  '    openJob(db.lavori.find(j=>j.id===id))});\n'
  '  w.querySelectorAll("tr.fgr").forEach(tr=>tr.onclick=e=>{const ids=tr.dataset.ids.split(",");\n'
  '    if(e.target.closest("td.pc")){const own=ids.filter(id=>utOf(db.lavori.find(j=>j.id===id)||{})===me),on=!own.every(id=>archSel.has(id));own.forEach(id=>on?archSel.add(id):archSel.delete(id));renderArchive();return}\n'
  '    openFatt(ids)});\n'
  '  updArchSel()}\n'
  'function updArchSel(){const ids=new Set(db.lavori.filter(j=>isArch(j)&&utOf(j)===me).map(j=>j.id));archSel.forEach(id=>{if(!ids.has(id))archSel.delete(id)});\n'
  '  const n=archSel.size;$("#archSelInfo").textContent=n?`${n} selezionat${n===1?"o":"i"}`:"Spunta i lavori di una stessa fattura";$("#archFatt").disabled=!n;$("#archNone").hidden=!n}\n'
  '$("#archFatt").onclick=()=>openFatt([...archSel]);\n'
  '$("#archNone").onclick=()=>{archSel.clear();renderArchive()};'),
 ('if(!list.length){$("#archWrap").innerHTML=','if(!list.length){updArchSel();$("#archWrap").innerHTML='),
 # Pagamenti: righe raggruppate per fattura
 ('const js=by.get(k).sort((a,b)=>socSort(a,b)||(a.dataPagamento','const js=by.get(k).sort((a,b)=>socSort(a,b)||fattSort(a,b)||(a.dataPagamento'),
 ('      ${js.map(j=>{const ps=pagStato(j),on=paySel.has(j.id);return `<tr class="row',
  '      ${fattGroups(js).map(g=>(g.k?`<tr class="fgr" data-ids="${g.js.map(j=>j.id).join(",")}" title="Clic per modificare la fattura di tutti questi lavori"><td class="pc"><input type="checkbox" class="pck"${g.js.every(j=>paySel.has(j.id))?" checked":""}></td><td>${fattHead(g.js)}</td><td></td><td></td><td></td><td></td>'
  '<td class="num"><b>${eur(g.js.reduce((s,j)=>s+(+j.importo||0),0))}</b></td><td class="pd"><label class="pdone" title="Segna pagata tutta la fattura"><input type="checkbox" class="pdk" data-ids="${g.js.map(j=>j.id).join(",")}"></label></td></tr>`:"")+g.js.map(j=>{const ps=pagStato(j),on=paySel.has(j.id);return `<tr class="row'),
 ('<span class="soc">${esc(j.socio)}</span>`:""}</div>${j.numPreventivo?`<div class="hint pvm">',
  '<span class="soc">${esc(j.socio)}</span>`:""}${j.numFattura&&!g.k?` <span class="hint">· Fatt. ${esc(j.numFattura)}</span>`:""}</div>${j.numPreventivo?`<div class="hint pvm">'),
 ('<input type="checkbox" class="pdk" data-id="${j.id}"></label></td></tr>`}).join("")}\n',
  '<input type="checkbox" class="pdk" data-id="${j.id}"></label></td></tr>`}).join("")).join("")}\n'),
 ('    markPaid(i.dataset.id?payVis.filter(j=>j.id===i.dataset.id):payVis.filter(j=>payKey(j)===i.dataset.g));return}\n',
  '    markPaid(i.dataset.id?payVis.filter(j=>j.id===i.dataset.id):i.dataset.ids?payVis.filter(j=>i.dataset.ids.split(",").includes(j.id)):payVis.filter(j=>payKey(j)===i.dataset.g));return}\n'
  '  const fr=e.target.closest("tr.fgr");if(fr){const ids=fr.dataset.ids.split(",");\n'
  '    if(e.target.closest("td.pc")){const on=!ids.every(id=>paySel.has(id));ids.forEach(id=>on?paySel.add(id):paySel.delete(id));renderPay();return}\n'
  '    openFatt(ids);return}\n'),
 ('$("#payNone").onclick=()=>{paySel.clear();renderPay()};','$("#payNone").onclick=()=>{paySel.clear();renderPay()};\n$("#payFatt").onclick=()=>openFatt([...paySel]);'),
 ('$("#payPdf").disabled=$("#payCsv").disabled=!s.length}','$("#payPdf").disabled=$("#payCsv").disabled=$("#payFatt").disabled=!s.length}'),
 # esportazione
 ('.sort((a,b)=>socSort(a,b)||paySort(a,b));','.sort((a,b)=>socSort(a,b)||(payKey(a)||"9999").localeCompare(payKey(b)||"9999")||fattSort(a,b)||paySort(a,b));'),
 ('"Socio","N° preventivo"','"Socio","N° preventivo","N° fattura","Data fattura"'),
 ('q(j.socio||""),q(j.numPreventivo||"")','q(j.socio||""),q(j.numPreventivo||""),q(j.numFattura||""),j.dataFattura?fmtD(j.dataFattura):""'),
 # PDF: riga "Fattura N" prima dei suoi lavori
 ('let tot=0,inc=0,curM=null,curS=null;','let tot=0,inc=0,curM=null,curS=null,curF=null;'),
 ('        T(M+10,y,monthLbl(k),10,1);TR(M+W-6,y,eur(sub),10,1);y-=24}}\n',
  '        T(M+10,y,monthLbl(k),10,1);TR(M+W-6,y,eur(sub),10,1);y-=24;curF=null}}\n'
  '    {const fk=fattKey(j);if(fk!==curF){curF=fk;if(fk){const g=list.filter(x=>fattKey(x)===fk&&(!opt.months||payKey(x)===payKey(j))&&(!opt.soci||socKey(x)===curS));\n'
  '      if(y<100)newPage(false);\n'
  '      c+=`1 0.97 0.93 rg ${M} ${(y-5).toFixed(1)} ${W} 17 re f 0.6 0.2 0.05 rg ${M} ${(y-5).toFixed(1)} 2 17 re f 0 g\\n`;\n'
  '      T(M+10,y,"Fattura "+j.numFattura+(j.dataFattura?" del "+fmtD(j.dataFattura):"")+"  -  "+g.length+" lavor"+(g.length===1?"o":"i"),9,1,"0.6 0.2 0.05");\n'
  '      TR(M+W-6,y,eur(g.reduce((s,x)=>s+(+x.importo||0),0)),9,1,"0.6 0.2 0.05");y-=20}}}\n'),
]
for f in sys.argv[1:]:
    s=open(f,encoding="utf-8").read()
    assert "cliLbl" in s and "fattKey" not in s,(f,"patch soci mancante o fattura già applicata")
    # righe dell'archivio -> archRows()
    a=s.index('${ys.map(j=>`<tr class="row" data-id="${j.id}">');b=s.index('.join("")}\n      </tbody></table></details>',a)+len('.join("")}')
    s=s[:a]+'${archRows(ys,scope)}'+s[b:]
    for x,y in R:
        assert s.count(x)==1,(f,x[:80],s.count(x)); s=s.replace(x,y)
    open(f,"w",encoding="utf-8").write(s); print("ok",f)
