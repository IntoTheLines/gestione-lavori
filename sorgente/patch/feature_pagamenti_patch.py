# Sezione "Pagamenti": lavori completati divisi per mese di pagamento, con spunte per scegliere
# cosa esportare in PDF/Excel. Toglie l'esportazione dalla sezione Clienti.
# Uso: python3 feature_pagamenti_patch.py file...
import sys

def rep(s, a, b, f):
    assert s.count(a) == 1, (f, a[:80])
    return s.replace(a, b)

def cut(s, start, end, new, f):
    i = s.index(start); k = s.index(end, i) + len(end)
    assert s.count(start) == 1, (f, start)
    return s[:i] + new + s[k:]

CSS = r'''/* ----- Pagamenti ----- */
.pgrp{background:var(--card);border:1px solid var(--line);border-left:6px solid var(--mc);border-radius:8px;margin-bottom:12px;overflow:hidden}
.pgh{display:flex;align-items:center;gap:10px;padding:9px 12px;background:var(--mb);cursor:pointer;user-select:none}
.pgh b{font-size:15px}.pgh .atot{margin-left:auto;text-align:right;font-weight:600}.pgh .atot small{display:block;font-weight:400;font-size:11px;color:#16a34a}
.pgrp table{border:0;border-radius:0;table-layout:fixed}
.pgrp th{cursor:default;background:#fff}
.pgrp th.pc,.pgrp td.pc{width:44px;text-align:center;padding-left:6px;padding-right:6px;cursor:pointer}
.pgrp th:nth-child(2){width:auto}.pgrp th:nth-child(3){width:15%}.pgrp th:nth-child(4){width:17%}.pgrp th:nth-child(5){width:13%}.pgrp th:nth-child(6){width:14%}
.pgrp tr.sel td{background:var(--mb)}
.pck{width:19px;height:19px;min-height:0!important;margin:0;accent-color:var(--acc);cursor:pointer;vertical-align:middle}
#paySelInfo{font-weight:600}
@media (max-width:900px){.tabs button[data-tab=pagamenti]::before{content:"💶"}
  .pgrp th:nth-child(3),.pgrp td:nth-child(3),.pgrp th:nth-child(5),.pgrp td:nth-child(5){display:none}
  .pgrp th,.pgrp td{padding:8px 6px}.pgrp th:nth-child(4){width:28%}.pgrp th:nth-child(6){width:30%}
  #payBar .spacer{display:none}#payBar .b{flex:1 1 calc(50% - 4px)}#payBar #qp{flex:1 1 100%}#payBar select{flex:1 1 100%}#paySelInfo{flex:1 1 100%}}
</style>'''

SECTION = r'''  <section id="tab-pagamenti" hidden>
    <div class="bar" id="payBar">
      <input id="qp" placeholder="Cerca…" style="min-width:200px">
      <select id="payY" title="Anno del pagamento"></select>
      <button class="b" id="payAll">☑ Seleziona tutti</button><button class="b" id="payNone">☐ Nessuno</button>
      <span id="paySelInfo" class="hint"></span>
      <div class="spacer"></div>
      <button class="b" id="payCsv">📊 Excel</button><button class="b p" id="payPdf">📄 Esporta PDF</button>
    </div>
    <div id="payWrap"></div>
  </section>

  <section id="tab-archivio" hidden>'''

PDF = r'''function pdfLavori(list,opt){ // opt: title, sub, cli (colonna cliente), months (fasce per mese di pagamento)
  const M=40,W=515,cols=opt.cli
    ?[{t:"Lavoro",w:150},{t:"Cliente",w:105,k:"cli"},{t:"N° fattura",w:62},{t:"Consegna",w:62},{t:"Pagato il",w:62},{t:"Importo",w:74,r:1}]
    :[{t:"Lavoro",w:190},{t:"N° fattura",w:78},{t:"Consegna",w:72},{t:"Pagato il",w:72},{t:"Importo",w:103,r:1}];
  const pages=[];let c="",y=0;
  const T=(x,yy,s,sz,b,col)=>{c+=`BT ${col?col+" rg ":""}/${b?"F2":"F1"} ${sz} Tf ${x.toFixed(1)} ${yy.toFixed(1)} Td (${pdfEsc(s)}) Tj ET\n`+(col?"0 g\n":"")};
  const TR=(xr,yy,s,sz,b,col)=>T(xr-pdfW(s,sz,b),yy,s,sz,b,col);
  const L=(x1,y1,x2,y2,g)=>{c+=`${g||0.85} G 0.6 w ${x1} ${y1.toFixed(1)} m ${x2} ${y2.toFixed(1)} l S\n`};
  const head=()=>{c+=`0.95 g ${M} ${(y-6).toFixed(1)} ${W} 20 re f 0 g\n`;let x=M+6;
    cols.forEach(k=>{k.r?TR(x+k.w-12,y,k.t,9,1):T(x,y,k.t,9,1);x+=k.w});y-=22};
  const newPage=first=>{if(c)pages.push(c);c="";y=800;
    TR(M+W,y,"Generato il "+fmtD(today()),9);y-=26;
    if(first){T(M,y,opt.title,18,1);y-=18;T(M,y,opt.sub,10,0,"0.42 0.45 0.5");y-=26}
    head()};
  const rgb=(hex,mix)=>[1,3,5].map(i=>((parseInt(hex.substr(i,2),16)/255)*(1-mix)+mix).toFixed(3)).join(" ");
  newPage(true);
  const fz=9.5;let tot=0,inc=0,curM=null;
  for(const j of list){
    if(opt.months){const k=payKey(j);
      if(k!==curM){curM=k;const sub=list.filter(x=>payKey(x)===k).reduce((s,x)=>s+(+x.importo||0),0);
        if(y<110)newPage(false);
        const col=k?MCOL[+k.slice(5,7)-1]:"#b0b6bf";
        c+=`${rgb(col,.72)} rg ${M} ${(y-6).toFixed(1)} ${W} 20 re f ${rgb(col,0)} rg ${M} ${(y-6).toFixed(1)} 4 20 re f 0 g\n`;
        T(M+10,y,monthLbl(k),10,1);TR(M+W-6,y,eur(sub),10,1);y-=24}}
    const lines=pdfWrap(j.descrizione,fz,cols[0].w-10,0);
    const cl=opt.cli?pdfWrap(cliName(j.cliente),fz,cols[1].w-10,0):[];
    const h=Math.max(lines.length,cl.length)*12+8;
    if(y-h<70){newPage(false)}
    let x=M+6;
    for(const k of cols){
      if(k.t==="Lavoro")lines.forEach((l,i)=>T(x,y-i*12,l,fz));
      else if(k.k==="cli")cl.forEach((l,i)=>T(x,y-i*12,l,fz,0,"0.3 0.33 0.38"));
      else if(k.t==="N° fattura")T(x,y,j.numFattura||"-",fz);
      else if(k.t==="Consegna")T(x,y,j.consegna?fmtD(j.consegna):"-",fz);
      else if(k.t==="Pagato il"){const pg=pagStato(j)===2;T(x,y,j.dataPagamento?fmtD(j.dataPagamento):(pg?"pagato":"-"),fz,0,!j.dataPagamento&&!pg?"0.6 0.62 0.65":"")}
      else TR(x+k.w-12,y,j.importo!==""&&j.importo!=null?eur(j.importo):"-",fz,1);
      x+=k.w}
    y-=h-6;L(M,y,M+W,y);y-=14;tot+=+j.importo||0;inc+=Math.min(+j.incassato||0,+j.importo||0)}
  if(!list.length){T(M+6,y,"Nessun lavoro selezionato.",10,0,"0.42 0.45 0.5");y-=20}
  if(y<120)newPage(false);
  y-=6;const rx=M+W-6,lx=M+W-230;
  [["Totale",tot,1]].forEach(([k,v,b])=>{T(lx,y,k,10,b);TR(rx,y,eur(v),10,b);y-=16});
  pages.push(c);
  return pdfBuild(pages.map((p,i)=>p+`BT /F1 8 Tf 0.5 g ${M+W/2-20} 28 Td (${pdfEsc("Pagina "+(i+1)+" di "+pages.length)}) Tj ET\n`))}
async function savePdf'''

PAYJS = r'''/* ---------- Pagamenti: lavori completati per mese di pagamento, spunte per esportare ---------- */
const MCOL=["#8fa8c8","#a99bc9","#8fbfa8","#b3c48c","#cdb98f","#d6a690","#c99aa6","#d2b27c","#9db8b0","#c3a184","#9ba0c6","#8fb3c4"]; // gen…dic, toni tenui
const payKey=j=>(j.dataPagamento||scadOf(j)||"").slice(0,7); // mese del pagamento (se manca: scadenza prevista)
const monthLbl=k=>{if(!k)return "Senza data di pagamento";const s=new Date(k+"-15T12:00").toLocaleDateString("it-IT",{month:"long",year:"numeric"});return s[0].toUpperCase()+s.slice(1)};
const payAll=()=>db.lavori.filter(j=>utOf(j)===me&&+j.stato>=2); // solo i miei, Completati o Consegnati
const paySort=(a,b)=>(payKey(a)||"9999").localeCompare(payKey(b)||"9999")||(a.dataPagamento||scadOf(a)||"").localeCompare(b.dataPagamento||scadOf(b)||"");
let paySel=new Set(),payVis=[];
const paySelected=()=>payAll().filter(j=>paySel.has(j.id)).sort(paySort);
function updPayInfo(){const s=paySelected(),t=s.reduce((a,j)=>a+(+j.importo||0),0);
  $("#paySelInfo").textContent=s.length?`${s.length} selezionat${s.length===1?"o":"i"} · ${eur(t)}`:"Spunta i lavori da esportare";
  $("#payPdf").disabled=$("#payCsv").disabled=!s.length}
function renderPay(){
  const all=payAll(),ids=new Set(all.map(j=>j.id));paySel.forEach(id=>{if(!ids.has(id))paySel.delete(id)});
  const yS=$("#payY"),yv=yS.value,yrs=[...new Set(all.map(j=>payKey(j).slice(0,4)).filter(Boolean))].sort().reverse();
  yS.innerHTML='<option value="">Tutti gli anni</option>'+yrs.map(y=>`<option value="${y}">${y}</option>`).join("")+(all.some(j=>!payKey(j))?'<option value="-">Senza data</option>':"");
  yS.value=[...yS.options].some(o=>o.value===yv)?yv:"";
  const q=$("#qp").value.toLowerCase(),fy=yS.value;
  payVis=all.filter(j=>{const k=payKey(j);if(fy==="-"?k:(fy&&!k.startsWith(fy)))return false;
    return !q||(j.descrizione+" "+cliName(j.cliente)+" "+(j.numFattura||"")+" "+(j.note||"")).toLowerCase().includes(q)});
  updPayInfo();
  if(!payVis.length){$("#payWrap").innerHTML='<div class="empty">'+(all.length?"Nessun lavoro corrisponde alla ricerca.":"Qui compaiono i tuoi lavori <b>Completati</b> e <b>Consegnati</b>, divisi per mese di pagamento.")+'</div>';return}
  const by=new Map();payVis.forEach(j=>{const k=payKey(j);if(!by.has(k))by.set(k,[]);by.get(k).push(j)});
  const ks=[...by.keys()].sort((a,b)=>!a?1:!b?-1:b.localeCompare(a));
  const dt=j=>j.dataPagamento?fmtD(j.dataPagamento):scadOf(j)?`<span class="hint">scad.</span> ${fmtD(scadOf(j))}`:'<span class="hint">—</span>';
  $("#payWrap").innerHTML=ks.map(k=>{const js=by.get(k).sort((a,b)=>(a.dataPagamento||scadOf(a)||"").localeCompare(b.dataPagamento||scadOf(b)||""));
    const col=k?MCOL[+k.slice(5,7)-1]:"#b0b6bf",t=js.reduce((s,j)=>s+(+j.importo||0),0),n=js.filter(j=>paySel.has(j.id)).length;
    return `<div class="pgrp" style="--mc:${col};--mb:${col}2e"><div class="pgh" data-g="${k}"><input type="checkbox" class="pck" data-g="${k}"${n&&n===js.length?" checked":""}${n&&n<js.length?" data-ind=1":""}>
      <b>${esc(monthLbl(k))}</b><span class="cnt">${js.length} lavor${js.length===1?"o":"i"}</span><span class="atot">${eur(t)}<small>netto ≈ ${eur(t*(1-TAX/100))}</small></span></div>
      <table><thead><tr><th class="pc"></th><th>Lavoro</th><th>N° fattura</th><th>Pagamento</th><th>Stato</th><th style="text-align:right">Importo</th></tr></thead><tbody>
      ${js.map(j=>{const ps=pagStato(j),on=paySel.has(j.id);return `<tr class="row${on?" sel":""}" data-id="${j.id}"><td class="pc"><input type="checkbox" class="pck" data-id="${j.id}"${on?" checked":""}></td>
        <td><b>${esc(j.descrizione)}</b><div class="hint">${esc(cliName(j.cliente))}</div></td><td>${esc(j.numFattura||"")}</td><td>${dt(j)}</td>
        <td>${ps>=0?`<span class="pill p${ps}">${PAG[ps]}</span>`:""}</td><td class="num">${eur(j.importo)}</td></tr>`}).join("")}
      </tbody></table></div>`}).join("");
  const w=$("#payWrap");w.querySelectorAll("input[data-ind]").forEach(i=>i.indeterminate=true);
}
$("#payWrap").addEventListener("click",e=>{
  const g=e.target.closest(".pgh"),pc=e.target.closest("td.pc"),tr=e.target.closest("tr.row");
  if(g){const js=payVis.filter(j=>payKey(j)===g.dataset.g),on=!js.every(j=>paySel.has(j.id));js.forEach(j=>on?paySel.add(j.id):paySel.delete(j.id));renderPay();return}
  if(pc&&tr){paySel.has(tr.dataset.id)?paySel.delete(tr.dataset.id):paySel.add(tr.dataset.id);renderPay();return}
  if(tr)openJob(db.lavori.find(j=>j.id===tr.dataset.id))});
$("#qp").addEventListener("input",renderPay);$("#payY").addEventListener("input",renderPay);
$("#payAll").onclick=()=>{payVis.forEach(j=>paySel.add(j.id));renderPay()};
$("#payNone").onclick=()=>{paySel.clear();renderPay()};
function payExportInfo(list){const cs=[...new Set(list.map(j=>j.cliente))],ms=[...new Set(list.map(payKey))].sort((a,b)=>!a?1:!b?-1:a.localeCompare(b));
  const lb=ms.map(k=>k?monthLbl(k).toLowerCase():"senza data");
  const sub="Pagamenti "+(ms.length===1?(ms[0]?"di "+lb[0]:"senza data"):ms.length<=3?"di "+lb.join(", "):"da "+lb[0]+" a "+lb.filter(x=>x!=="senza data").pop());
  const one=cs.length===1?cliName(cs[0]):"";
  return {title:one||"Riepilogo pagamenti",sub,cli:!one,name:("Pagamenti "+(one?one+" ":"")+today()).replace(/[\\/:*?"<>|]+/g,"-")}}
$("#payPdf").onclick=async()=>{const list=paySelected();if(!list.length)return;const o=payExportInfo(list);
  try{await savePdf(o.name+".pdf",pdfLavori(list,{title:o.title,sub:o.sub,cli:o.cli,months:true}))}catch(err){alert("PDF non salvato: "+(err.message||err))}};
$("#payCsv").onclick=async()=>{const list=paySelected();if(!list.length)return;const nm=payExportInfo(list).name+".csv";
  const q=v=>{v=String(v??"");return /[;"\n]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v};
  const num=v=>v===""||v==null?"":String(v).replace(".",",");
  const rows=[["Mese pagamento","Lavoro","Cliente","N° fattura","Data consegna","Data pagamento","Importo (€)","Incassato (€)"].join(";"),
    ...list.map(j=>[q(monthLbl(payKey(j))),q(j.descrizione),q(cliName(j.cliente)),q(j.numFattura||""),j.consegna?fmtD(j.consegna):"",j.dataPagamento?fmtD(j.dataPagamento):"",num(j.importo),num(j.incassato)].join(";"))];
  const str="﻿"+rows.join("\r\n")+"\r\n";
  try{if(window.desktop&&desktop.pick){const p=await desktop.pick("csv",nm);if(!p)return;await desktop.write(p,str);if(desktop.open&&confirm("File salvato in:\n"+p+"\n\nAprirlo in Excel adesso?"))desktop.open(p);return}
    const blob=new Blob([str],{type:"text/csv;charset=utf-8"});const file=new File([blob],nm,{type:"text/csv"});
    if(isNarrow()&&navigator.canShare&&navigator.canShare({files:[file]})){try{await navigator.share({files:[file],title:nm});return}catch(e){if(e.name==="AbortError")return}}
    const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=nm;document.body.appendChild(a);a.click();a.remove()}
  catch(err){alert("File non salvato: "+(err.message||err))}};

'''

for f in sys.argv[1:]:
    s = open(f, encoding="utf-8").read()
    # stile
    s = rep(s, "</style>\n</head>", CSS + "\n</head>", f)
    # scheda
    s = rep(s, '<button data-tab="clienti">Clienti</button><button data-tab="archivio">Archivio</button>',
            '<button data-tab="clienti">Clienti</button><button data-tab="pagamenti">Pagamenti</button><button data-tab="archivio">Archivio</button>', f)
    s = rep(s, '\n      <button class="b" id="btnPdf">📄 Esporta PDF</button>', '', f)
    s = rep(s, '  <section id="tab-archivio" hidden>', SECTION, f)
    # niente PDF nella scheda cliente
    s = rep(s, '\n      <button type="button" class="b" id="btnCliPdf">📄 PDF lavori</button>', '', f)
    s = rep(s, '$("#btnCliPdf").style.display=c?"":"none";', '', f)
    s = cut(s, '<dialog id="dPdf">', '</dialog>\n\n', '', f)
    # cambio scheda
    s = rep(s, '$("#tab-lavori").hidden=tab==="clienti"||tab==="archivio"||tab==="appunti";',
            '$("#tab-lavori").hidden=tab==="clienti"||tab==="archivio"||tab==="appunti"||tab==="pagamenti";$("#tab-pagamenti").hidden=tab!=="pagamenti";', f)
    s = rep(s, 'renderClients();renderArchive();renderNotes()}', 'renderClients();renderPay();renderArchive();renderNotes()}', f)
    # PDF generico + nuova sezione al posto del dialogo per cliente
    s = cut(s, 'function pdfLavori(cid,list,opt){', 'async function savePdf', PDF, f)
    s = cut(s, 'function pdfList(){', '$("#btnCliPdf").onclick=()=>{const c=editCli;$("#dCli").close();openPdf(c?.id)};\n', PAYJS, f)
    open(f, "w", encoding="utf-8").write(s)
    print("ok", f)
