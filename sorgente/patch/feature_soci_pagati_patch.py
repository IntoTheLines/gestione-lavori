# 1.9.0 - Pagamenti: spunta "Pagato" (mese o singolo lavoro) -> il lavoro va in Archivio e sparisce da Pagamenti.
# Soci del cliente (es. F2 fotografia: Marco, Luca): elenco nella scheda cliente, scelta del socio nella scheda lavoro,
# socio mostrato in liste/Pagamenti/Archivio, filtro in Pagamenti, PDF diviso per socio (una pagina ciascuno) con totali.
# Uso: python3 feature_soci_pagati_patch.py file...
import sys
SOC='${j.socio?` <span class="soc">${esc(j.socio)}</span>`:""}'
R=[
 # CSS
 ('#paySelInfo{font-weight:600}',
  '#paySelInfo{font-weight:600}\n.soc{display:inline-block;padding:0 7px;border-radius:9px;background:#e0e7ff;color:#3730a3;font-weight:600;font-size:11px;line-height:17px;vertical-align:1px}\n'
  '.pdone{display:inline-flex;align-items:center;gap:5px;font-size:12px;font-weight:600;color:#166534;background:#dcfce7;border-radius:6px;padding:3px 8px;cursor:pointer;white-space:nowrap}\n'
  '.pdone input{accent-color:#16a34a}.pgrp td.pd{text-align:center}.pgrp th:nth-child(8){width:78px;text-align:center}.pgh .late{color:var(--red);font-size:12px;font-weight:600}'),
 ('.pgrp th,.pgrp td{padding:8px 6px}.pgrp th:nth-child(5){width:28%}.pgrp th:nth-child(7){width:30%}',
  '.pgrp th,.pgrp td{padding:8px 6px}.pgrp th:nth-child(5){width:26%}.pgrp th:nth-child(7){width:27%}.pgrp th:nth-child(8){width:50px;font-size:0}.pgrp th:nth-child(8)::after{content:"✔";font-size:13px}.pgh{flex-wrap:wrap;gap:6px 8px}.pgh .pdone{padding:3px 7px}'),
 # barra Pagamenti: filtro socio
 ('      <select id="payY" title="Anno del pagamento"></select>\n',
  '      <select id="payY" title="Anno del pagamento"></select>\n      <select id="paySoc" title="Socio" hidden></select>\n'),
 # scheda cliente: soci
 ('      <label class="full">Indirizzo / P.IVA<input id="cAddr"></label>\n',
  '      <label class="full">Indirizzo / P.IVA<input id="cAddr"></label>\n      <label class="full">Soci <span class="hint" style="display:inline">uno per riga, se ognuno ha le sue fatture (es. Marco e Luca)</span><textarea id="cSoci" rows="2" placeholder="Marco&#10;Luca"></textarea></label>\n'),
 ('$("#cAddr").value=c?.addr||"";','$("#cAddr").value=c?.addr||"";$("#cSoci").value=(c?.soci||[]).join("\\n");'),
 ('addr:$("#cAddr").value.trim(),','addr:$("#cAddr").value.trim(),soci:[...new Set($("#cSoci").value.split(/[\\n,]+/).map(s=>s.trim()).filter(Boolean))],'),
 ('<td><b>${esc(c.nome)}</b></td>','<td><b>${esc(c.nome)}</b>${c.soci?.length?`<div class="hint">Soci: ${esc(c.soci.join(", "))}</div>`:""}</td>'),
 # scheda lavoro: socio
 ('      <label class="full">Descrizione del lavoro<input id="jDesc" required></label>\n',
  '      <label class="full" id="jSocioL" style="display:none">Socio<select id="jSocio"></select></label>\n      <label class="full">Descrizione del lavoro<input id="jDesc" required></label>\n'),
 ('const cliName=id=>(db.clienti.find(c=>c.id===id)||{}).nome||"—";',
  'const cliName=id=>(db.clienti.find(c=>c.id===id)||{}).nome||"—";\n'
  'const cliSoci=id=>(db.clienti.find(c=>c.id===id)||{}).soci||[];\n'
  'const cliLbl=j=>cliName(j.cliente)+(j.socio?" · "+j.socio:""); // cliente + socio'),
 ('function openJob(j){\n',
  'function updSoci(v){const s=cliSoci($("#jCli").value),o=[...s];if(v&&!o.includes(v))o.push(v);\n'
  '  $("#jSocio").innerHTML=\'<option value="">— scegli socio —</option>\'+o.map(x=>`<option>${esc(x)}</option>`).join("");$("#jSocio").value=v||"";\n'
  '  $("#jSocioL").style.display=o.length?"":"none";$("#jSocio").required=s.length>0}\n'
  '$("#jCli").addEventListener("change",()=>updSoci(""));\n'
  'function openJob(j){\n'),
 ('$("#newCli").classList.remove("on");updOm();','$("#newCli").classList.remove("on");updSoci(j?.socio||"");updOm();'),
 ('fillCliSelects(c.id);$("#newCliName").value="";','fillCliSelects(c.id);updSoci("");$("#newCliName").value="";'),
 ('numPreventivo:$("#jPrev").value.trim(),\n','numPreventivo:$("#jPrev").value.trim(),socio:$("#jSocioL").style.display==="none"?"":$("#jSocio").value,\n'),
 # Archivio: socio accanto al lavoro
 ('<tr class="row" data-id="${j.id}"><td><b>${esc(j.descrizione)}</b>${!scope?','<tr class="row" data-id="${j.id}"><td><b>${esc(j.descrizione)}</b>'+SOC+'${!scope?'),
 # Pagamenti: solo quelli ancora da pagare
 ('const payAll=()=>db.lavori.filter(j=>utOf(j)===me&&+j.stato>=2&&!j.omaggio);',
  'const payAll=()=>db.lavori.filter(j=>utOf(j)===me&&+j.stato>=2&&!j.omaggio&&pagStato(j)!==2); // pagati -> Archivio\n'
  'const socKey=j=>j.socio?cliName(j.cliente)+" · "+j.socio:"";\n'
  'const socSort=(a,b)=>{const x=socKey(a),y=socKey(b);return x===y?0:!x?1:!y?-1:x.localeCompare(y)};'),
 ('  const q=$("#qp").value.toLowerCase(),fy=yS.value;\n  payVis=all.filter(j=>{const k=payKey(j);if(fy==="-"?k:(fy&&!k.startsWith(fy)))return false;\n',
  '  const sS=$("#paySoc"),sv=sS.value,ss=[...new Set(all.map(socKey).filter(Boolean))].sort();\n'
  '  sS.innerHTML=\'<option value="">Tutti i soci</option>\'+ss.map(s=>`<option value="${esc(s)}">${esc(s)}</option>`).join("");sS.hidden=!ss.length;\n'
  '  sS.value=ss.includes(sv)?sv:"";const fs=sS.value;\n'
  '  const q=$("#qp").value.toLowerCase(),fy=yS.value;\n  payVis=all.filter(j=>{const k=payKey(j);if(fy==="-"?k:(fy&&!k.startsWith(fy)))return false;if(fs&&socKey(j)!==fs)return false;\n'),
 ('(all.length?"Nessun lavoro corrisponde alla ricerca.":"Qui compaiono i tuoi lavori <b>Completati</b> e <b>Consegnati</b>, divisi per mese di pagamento.")',
  '(all.length?"Nessun lavoro corrisponde alla ricerca.":"Qui compaiono i tuoi lavori <b>Completati</b> e <b>Consegnati</b> ancora da pagare, divisi per mese. Quando spunti <b>Pagato</b> il lavoro va in Archivio.")'),
 ('const js=by.get(k).sort((a,b)=>(a.dataPagamento||scadOf(a)||"").localeCompare(b.dataPagamento||scadOf(b)||""));',
  'const js=by.get(k).sort((a,b)=>socSort(a,b)||(a.dataPagamento||scadOf(a)||"").localeCompare(b.dataPagamento||scadOf(b)||""));'),
 ('<b>${esc(monthLbl(k))}</b><span class="cnt">${js.length} lavor${js.length===1?"o":"i"}</span><span class="atot">',
  '<b>${esc(monthLbl(k))}</b><span class="cnt">${js.length} lavor${js.length===1?"o":"i"}</span>${k&&k<cm?\'<span class="late">⚠ scaduto</span>\':""}'
  '<label class="pdone" title="Segna come pagati tutti i lavori di questo mese"><input type="checkbox" class="pdk" data-g="${k}"><span class="t">Pagato</span></label><span class="atot">'),
 ('<th>Stato</th><th style="text-align:right">Importo</th></tr></thead><tbody>',
  '<th>Stato</th><th style="text-align:right">Importo</th><th>Pagato</th></tr></thead><tbody>'),
 ('<td><b>${esc(j.descrizione)}</b><div class="hint">${esc(cliName(j.cliente))}</div>${j.numPreventivo?`<div class="hint pvm">',
  '<td><b>${esc(j.descrizione)}</b><div class="hint">${esc(cliName(j.cliente||""))}'+SOC+'</div>${j.numPreventivo?`<div class="hint pvm">'),
 ('<td class="num">${eur(j.importo)}</td></tr>`}).join("")}\n      </tbody></table></div>`}).join("");',
  '<td class="num">${eur(j.importo)}</td><td class="pd"><label class="pdone" title="Segna come pagato"><input type="checkbox" class="pdk" data-id="${j.id}"></label></td></tr>`}).join("")}\n      </tbody></table></div>`}).join("");'),
 ('$("#payWrap").addEventListener("click",e=>{\n',
  'function markPaid(js){\n'
  '  const ok=js.filter(j=>+j.importo>0),no=js.length-ok.length;\n'
  '  if(!ok.length){alert("Per segnarlo come pagato serve l\'importo: aprilo e scrivi l\'importo totale.");return}\n'
  '  const t=ok.reduce((s,j)=>s+(+j.importo||0),0);\n'
  '  if(!confirm((ok.length===1?`Segnare come pagato "${ok[0].descrizione}"`:`Segnare come pagati ${ok.length} lavori`)+` (${eur(t)})?\\n\\nSpariranno da Pagamenti e andranno in Archivio (da lì puoi riaprirli e correggere).`+(no?`\\n\\n${no} lavor${no===1?"o":"i"} senza importo rest${no===1?"a":"ano"} qui.`:"")))return;\n'
  '  ok.forEach(j=>{j.incassato=+j.importo;if(!j.dataPagamento)j.dataPagamento=today();if(+j.stato<3)j.stato=3;j.avanzamento=100;paySel.delete(j.id);touch(j)});\n'
  '  save();render()}\n'
  '$("#payWrap").addEventListener("click",e=>{\n'
  '  const pd=e.target.closest(".pdone");if(pd){e.preventDefault();e.stopPropagation();const i=pd.querySelector("input");\n'
  '    markPaid(i.dataset.id?payVis.filter(j=>j.id===i.dataset.id):payVis.filter(j=>payKey(j)===i.dataset.g));return}\n'),
 ('$("#qp").addEventListener("input",renderPay);','$("#qp").addEventListener("input",renderPay);$("#paySoc").addEventListener("input",renderPay);'),
 # esportazione: divisa per socio
 ('const paySelected=()=>payAll().filter(j=>paySel.has(j.id)).sort(paySort);',
  'const paySelected=()=>payAll().filter(j=>paySel.has(j.id)).sort((a,b)=>socSort(a,b)||paySort(a,b));'),
 ('  const one=cs.length===1?cliName(cs[0]):"";\n',
  '  const ss=[...new Set(list.map(j=>j.socio||""))],one=cs.length===1?cliName(cs[0])+(ss.length===1&&ss[0]?" - "+ss[0]:""):"";\n'),
 ('pdfLavori(list,{title:o.title,sub:o.sub,cli:o.cli,months:true})','pdfLavori(list,{title:o.title,sub:o.sub,cli:o.cli,months:true,soci:list.some(j=>j.socio)})'),
 ('"Mese pagamento","Lavoro","Cliente","N° preventivo"','"Mese pagamento","Lavoro","Cliente","Socio","N° preventivo"'),
 ('q(cliName(j.cliente)),q(j.numPreventivo||"")','q(cliName(j.cliente)),q(j.socio||""),q(j.numPreventivo||"")'),
 # PDF
 ('const fz=9.5;let tot=0,inc=0,curM=null;\n  for(const j of list){\n    if(opt.months){const k=payKey(j);\n      if(k!==curM){curM=k;const sub=list.filter(x=>payKey(x)===k).reduce((s,x)=>s+(+x.importo||0),0);',
  'const fz=9.5;let tot=0,inc=0,curM=null,curS=null;const sTot=new Map();\n  for(const j of list){\n'
  '    if(opt.soci){const sk=socKey(j);\n'
  '      if(sk!==curS){if(curS!==null)newPage(false);else if(y<130)newPage(false);curS=sk;curM=null;\n'
  '        const sub=list.filter(x=>socKey(x)===sk).reduce((s,x)=>s+(+x.importo||0),0);sTot.set(sk,sub);\n'
  '        c+=`0.22 0.25 0.32 rg ${M} ${(y-8).toFixed(1)} ${W} 26 re f\\n`;\n'
  '        T(M+10,y,sk?"Socio: "+j.socio+"  ("+cliName(j.cliente)+")":"Altri lavori",12,1,"1 1 1");TR(M+W-8,y,eur(sub),12,1,"1 1 1");y-=34}}\n'
  '    if(opt.months){const k=payKey(j);\n      if(k!==curM){curM=k;const sub=list.filter(x=>payKey(x)===k&&(!opt.soci||socKey(x)===curS)).reduce((s,x)=>s+(+x.importo||0),0);'),
 ('const cl=opt.cli?pdfWrap(cliName(j.cliente),','const cl=opt.cli?pdfWrap(cliLbl(j),'),
 ('  [["Totale",tot,1]].forEach(([k,v,b])=>{','  [...[...sTot].map(([k,v])=>[k?"Totale "+k:"Totale altri lavori",v,0]),["Totale",tot,1]].forEach(([k,v,b])=>{'),
 ('const rx=M+W-6,lx=M+W-230;','const rx=M+W-6,lx=M+W-330;'),
]
# cliente + socio ovunque si mostra o si cerca il cliente di un lavoro (dopo le righe sopra)
RA=[('esc(cliName(j.cliente))','esc(cliLbl(j))'),('cliName(j.cliente)+" "','cliLbl(j)+" "')]
for f in sys.argv[1:]:
    s=open(f,encoding="utf-8").read()
    assert "cliLbl" not in s,(f,"già applicata")
    for a,b in R:
        assert s.count(a)==1,(f,a[:80],s.count(a)); s=s.replace(a,b)
    for a,b in RA: s=s.replace(a,b)
    open(f,"w",encoding="utf-8").write(s); print("ok",f)
