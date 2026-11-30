# Vista "Calendario" in I miei lavori / Team: timeline del mese, una barra per lavoro
# dalla data di inserimento (creato) alla consegna. Uso: python3 feature_calendario_patch.py file...
import sys

CSS = r'''/* ----- Calendario a timeline ----- */
.calbar{display:flex;align-items:center;gap:8px;margin-bottom:10px;flex-wrap:wrap}
.calbar b{font-size:17px;min-width:150px;text-align:center}
.tlw{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:8px;-webkit-overflow-scrolling:touch}
.tl{--lw:230px;--dw:34px;display:grid;grid-template-columns:var(--lw) repeat(var(--nd),minmax(var(--dw),1fr));min-width:calc(var(--lw) + var(--nd) * var(--dw));position:relative}
.tl>div{border-bottom:1px solid var(--line);min-height:40px}
.tlh{position:sticky;left:0;z-index:2;background:var(--card);padding:6px 10px;border-right:1px solid var(--line);overflow:hidden;cursor:pointer}
.tlh b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:13px}.tlh .hint{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
.tlh.hd{cursor:default;font-size:12px;color:var(--muted);font-weight:600;display:flex;align-items:flex-end}
.tld{border-left:1px solid #f0f1f4;font-size:11px;color:var(--muted);text-align:center;padding-top:4px;line-height:1.25}
.tld.we{background:#f7f8fa}.tld.td{background:#efedfd;color:var(--acc);font-weight:700}
.tlc{border-left:1px solid #f3f4f6}.tlc.we{background:#fafbfc}.tlc.td{background:#f5f3ff}
.tlb{align-self:center;height:24px;margin:0 2px;border-radius:6px;color:#fff;font-size:12px;font-weight:600;padding:0 8px;display:flex;align-items:center;gap:4px;
  white-space:nowrap;overflow:hidden;cursor:pointer;box-shadow:0 1px 2px rgba(0,0,0,.12);z-index:1;border:0!important;min-height:0!important}
.tlb.cl{border-top-left-radius:0;border-bottom-left-radius:0;margin-left:0}.tlb.cr{border-top-right-radius:0;border-bottom-right-radius:0;margin-right:0}
.tlb.late{box-shadow:0 0 0 2px var(--red)}
.tlb:hover{filter:brightness(1.08)}
.tlleg{display:flex;gap:14px;flex-wrap:wrap;margin-top:8px;font-size:12px;color:var(--muted);align-items:center}.tlleg i{display:inline-block;width:12px;height:12px;border-radius:3px;vertical-align:-2px;margin-right:4px}
@media (max-width:900px){.tl{--lw:120px;--dw:30px}.tlh{padding:5px 6px}.calbar b{min-width:0;flex:1}.calbar .b{min-height:40px}}
</style>'''

JS = r'''/* ---------- Calendario: timeline del mese ---------- */
let calM=today().slice(0,7);
const calStart=j=>j.creato&&(!j.consegna||j.creato<=j.consegna)?j.creato:(j.consegna||j.creato||"");
function renderCal(list,own,t){
  const [Y,Mo]=calM.split("-").map(Number),nd=new Date(Y,Mo,0).getDate(),m0=calM+"-01",m1=calM+"-"+String(nd).padStart(2,"0");
  const nod=list.filter(j=>!j.consegna&&!j.creato).length;
  const rows=list.filter(j=>{const s=calStart(j),e=j.consegna||s;return s&&s<=m1&&e>=m0})
    .sort((a,b)=>(a.consegna||"9999").localeCompare(b.consegna||"9999")||calStart(a).localeCompare(calStart(b)));
  const dow=d=>new Date(Y,Mo-1,d).getDay(),we=d=>dow(d)===0||dow(d)===6,isT=d=>calM+"-"+String(d).padStart(2,"0")===t;
  const WD=["D","L","M","M","G","V","S"];
  const days=[...Array(nd)].map((_,i)=>i+1);
  const lbl=new Date(Y,Mo-1,15).toLocaleDateString("it-IT",{month:"long",year:"numeric"});
  let h=`<div class="calbar"><button class="b" id="calPrev" title="Mese prima">◀</button><b>${lbl[0].toUpperCase()+lbl.slice(1)}</b><button class="b" id="calNext" title="Mese dopo">▶</button><button class="b" id="calToday">Oggi</button>
    <span class="hint">${rows.length} lavor${rows.length===1?"o":"i"} in questo mese · barra dal giorno di inserimento alla consegna</span></div>`;
  h+=`<div class="tlw"><div class="tl" style="--nd:${nd}"><div class="tlh hd">Lavoro</div>${days.map(d=>`<div class="tld${we(d)?" we":""}${isT(d)?" td":""}">${WD[dow(d)]}<br><b>${d}</b></div>`).join("")}`;
  if(!rows.length)h+=`<div class="tlh hd" style="grid-column:1/-1;justify-content:center;align-items:center">Nessun lavoro in questo mese.</div>`;
  rows.forEach((j,r)=>{const s=calStart(j),e=j.consegna||s,a=s<m0?1:+s.slice(8),b=e>m1?nd:+e.slice(8),row=r+2;
    const late=j.stato!=3&&j.consegna&&j.consegna<t;
    h+=`<div class="tlh" data-id="${j.id}" style="grid-row:${row}"><b>${esc(j.descrizione)}</b><span class="hint">${esc(cliName(j.cliente))}${j.consegna?" · 📅 "+fmtD(j.consegna):""}</span></div>`;
    h+=days.map(d=>`<div class="tlc${we(d)?" we":""}${isT(d)?" td":""}" style="grid-row:${row};grid-column:${d+1}"></div>`).join("");
    h+=`<button type="button" class="tlb${s<m0?" cl":""}${e>m1?" cr":""}${late?" late":""}" data-id="${j.id}" style="grid-row:${row};grid-column:${a+1}/${b+2};background:${COL[+j.stato||0]}"
      title="${esc(j.descrizione)} · ${esc(cliName(j.cliente))}${j.creato?" · inserito il "+fmtD(j.creato):""}${j.consegna?" · consegna "+fmtD(j.consegna):""}">${s<m0?"◀ ":""}${esc(j.descrizione)}${e>m1?" ▶":""}</button>`});
  h+=`</div></div><div class="tlleg">${STATI.map((s,i)=>`<span><i style="background:${COL[i]}"></i>${s}</span>`).join("")}<span><i style="background:#fff;box-shadow:0 0 0 2px var(--red)"></i>In ritardo</span>${nod?`<span>${nod} lavor${nod===1?"o":"i"} senza date non mostrat${nod===1?"o":"i"}</span>`:""}</div>`;
  const w=$("#jobsWrap");w.innerHTML=h;
  w.querySelectorAll("[data-id]").forEach(el=>el.onclick=()=>openJob(db.lavori.find(x=>x.id===el.dataset.id)));
  $("#calPrev").onclick=()=>{const d=new Date(Y,Mo-2,1);calM=d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0");renderJobs()};
  $("#calNext").onclick=()=>{const d=new Date(Y,Mo,1);calM=d.getFullYear()+"-"+String(d.getMonth()+1).padStart(2,"0");renderJobs()};
  $("#calToday").onclick=()=>{calM=today().slice(0,7);renderJobs()};
  const tw=w.querySelector(".tlw"),td=w.querySelector(".tld.td");if(tw&&td)tw.scrollLeft=Math.max(0,td.offsetLeft-tw.clientWidth/2);
}
function renderJobs(){'''

def rep(s,a,b,f):
    assert s.count(a)==1,(f,a[:70]); return s.replace(a,b)

for f in sys.argv[1:]:
    s=open(f,encoding="utf-8").read()
    s=rep(s,"</style>\n</head>",CSS+"\n</head>",f)
    s=rep(s,'<button data-v="board">▦ Bacheca</button></div>','<button data-v="board">▦ Bacheca</button><button data-v="cal">📅 Calendario</button></div>',f)
    s=rep(s,"function renderJobs(){",JS,f)
    s=rep(s,'.filter(g=>g.items.length||view==="board");\n','.filter(g=>g.items.length||view==="board");\n  if(view==="cal"){renderCal(list,own,t);return}\n',f)
    open(f,"w",encoding="utf-8").write(s);print("ok",f)
