# Lavori "omaggio": spunta nella scheda lavoro; non risultano da pagare, non entrano
# in Da incassare / netto / totali, non compaiono in Pagamenti, vanno in Archivio appena consegnati.
# Uso: python3 feature_omaggio_patch.py file...
import sys
R=[
 # stato pagamento: 3 = Omaggio
 ('const PAG=["Non pagato","Acconto","Pagato"];','const PAG=["Non pagato","Acconto","Pagato","🎁 Omaggio"];'),
 ('function pagStato(j){const imp=','const impOf=j=>j.omaggio?0:(+j.importo||0); // importo che conta nei totali\nconst omT=j=>j.omaggio?"🎁 ":"";\nfunction pagStato(j){if(j.omaggio)return 3;const imp='),
 ('.p2{background:#dcfce7;color:#166534}','.p2{background:#dcfce7;color:#166534}.p3{background:#f3e8ff;color:#7e22ce}'),
 # filtro "Da incassare" esclude gli omaggi
 ('if(fp==="aperti"?(ps===2||ps===-1):','if(fp==="aperti"?(ps>=2||ps===-1):'),
 ('scad:j=>pagStato(j)===2?"9999":','scad:j=>pagStato(j)>=2?"9999":'),
 # riepilogo e popup mesi
 ('const daInc=base.reduce((s,j)=>s+Math.max(0,(+j.importo||0)-(+j.incassato||0)),0);','const daInc=base.reduce((s,j)=>s+Math.max(0,impOf(j)-(+j.incassato||0)),0);'),
 ('for(const j of all){const imp=+j.importo||0,inc=Math.min(+j.incassato||0,imp||Infinity);','for(const j of all){if(j.omaggio)continue;const imp=+j.importo||0,inc=Math.min(+j.incassato||0,imp||Infinity);'),
 # data pagamento
 ('const payDateHtml=j=>{const ps=pagStato(j);\n','const payDateHtml=j=>{const ps=pagStato(j);if(ps===3)return \'<span class="hint">non da pagare</span>\';\n'),
 # scheda lavoro
 ('      <label>Importo totale (€)<input type="number" id="jImp" min="0" step="0.01"></label>',
  '      <label class="full chk"><input type="checkbox" id="jOm"> 🎁 Omaggio <span class="hint" style="display:inline">non va pagato e non conta in Da incassare</span></label>\n      <label>Importo totale (€)<input type="number" id="jImp" min="0" step="0.01"></label>'),
 ('function updPagLabel(){const ps=pagStato({importo:$("#jImp").value,incassato:$("#jPaid").value});',
  'function updOm(){const om=$("#jOm").checked,ro=$("#dJob").classList.contains("ro");["#jPaid","#jTerm","#jScad","#jPayDate"].forEach(s=>$(s).disabled=om||ro);updPagLabel()}\n$("#jOm").onchange=updOm;\nfunction updPagLabel(){const ps=pagStato({importo:$("#jImp").value,incassato:$("#jPaid").value,omaggio:$("#jOm").checked});'),
 ('$("#jImp").value=j?.importo??"";','$("#jOm").checked=!!j?.omaggio;$("#jImp").value=j?.importo??"";'),
 ('$("#newCli").classList.remove("on");updPagLabel();','$("#newCli").classList.remove("on");updOm();'),
 ('scadenza:$("#jScad").dataset.manual?$("#jScad").value:"",note:$("#jNote").value});','scadenza:$("#jScad").dataset.manual?$("#jScad").value:"",note:$("#jNote").value,omaggio:$("#jOm").checked});'),
 # archivio: consegnato + (pagato o omaggio)
 ('const isArch=j=>j.stato==3&&pagStato(j)===2;','const isArch=j=>j.stato==3&&pagStato(j)>=2;'),
 ('const tot=a=>a.reduce((s,j)=>s+(+j.importo||0),0);\n  const money=','const tot=a=>a.reduce((s,j)=>s+impOf(j),0);\n  const money='),
 ('<td class="num">${eur(j.importo)}${j.numFattura?`<div class="hint">Fatt. ${esc(j.numFattura)}</div>`:""}</td><td><div class="note">${esc(j.note)}</div></td></tr>`).join("")}',
  '<td class="num">${j.omaggio?\'<span class="pill p3">🎁 Omaggio</span>\':eur(j.importo)}${j.numFattura?`<div class="hint">Fatt. ${esc(j.numFattura)}</div>`:""}</td><td><div class="note">${esc(j.note)}</div></td></tr>`).join("")}'),
 # Pagamenti: gli omaggi non si incassano
 ('const payAll=()=>db.lavori.filter(j=>utOf(j)===me&&+j.stato>=2);','const payAll=()=>db.lavori.filter(j=>utOf(j)===me&&+j.stato>=2&&!j.omaggio);'),
 # Clienti
 ('const due=js.reduce((s,j)=>s+Math.max(0,(+j.importo||0)-(+j.incassato||0)),0);','const due=js.reduce((s,j)=>s+Math.max(0,impOf(j)-(+j.incassato||0)),0);'),
 # lista PC: importo non mostrato per gli omaggi
 ('<td class="num">${j.importo?eur(j.importo):""}${j.numFattura?','<td class="num">${j.importo&&!j.omaggio?eur(j.importo):""}${j.numFattura?'),
 ('<td>${esc(j.numPreventivo||"")}</td><td><b>${esc(j.descrizione)}</b>${own(j)}</td>','<td>${esc(j.numPreventivo||"")}</td><td><b>${omT(j)}${esc(j.descrizione)}</b>${own(j)}</td>'),
]
# righe ripetute (bacheca + telefono)
RA=[
 ('${pagStato(j)>=0&&(scadOf(j)||j.dataPagamento)?','${pagStato(j)>=0&&pagStato(j)<3&&(scadOf(j)||j.dataPagamento)?',2),
 ('Prev. ${esc(j.numPreventivo)} · </span>`:""}${esc(j.descrizione)}</div>','Prev. ${esc(j.numPreventivo)} · </span>`:""}${omT(j)}${esc(j.descrizione)}</div>',2),
 ('${j.importo?`<span>${eur(j.importo)}</span>`:""}','${j.importo&&!j.omaggio?`<span>${eur(j.importo)}</span>`:""}',1),
 ('${j.importo?`<b>${eur(j.importo)}${j.numFattura?','${j.importo&&!j.omaggio?`<b>${eur(j.importo)}${j.numFattura?',1),
]
for f in sys.argv[1:]:
    s=open(f,encoding="utf-8").read()
    assert "impOf" not in s,(f,"già applicata")
    for a,b in R:
        assert s.count(a)==1,(f,a[:70],s.count(a)); s=s.replace(a,b)
    for a,b,n in RA:
        assert s.count(a)==n,(f,a[:70],s.count(a)); s=s.replace(a,b)
    open(f,"w",encoding="utf-8").write(s); print("ok",f)
