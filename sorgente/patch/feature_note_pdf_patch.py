# PDF Pagamenti: colonna Note dei lavori, pagina orizzontale per farci stare tutte le colonne.
import sys
R=[
 ('function pdfBuild(pages){','function pdfBuild(pages,land){'),
 ('/MediaBox [0 0 595 842]','/MediaBox [0 0 ${land?"842 595":"595 842"}]'),
 ('''  const M=40,W=515,cols=opt.cli
    ?[{t:"Cliente",w:95,k:"cli"},{t:"Lavoro",w:130},{t:"N° preventivo",w:66},{t:"Consegna",w:57},{t:"Scadenza pagamento",w:95},{t:"Importo",w:72,r:1}]
    :[{t:"Lavoro",w:175},{t:"N° preventivo",w:75},{t:"Consegna",w:70},{t:"Scadenza pagamento",w:100},{t:"Importo",w:95,r:1}];''',
  '''  const M=40,W=762,TOP=555,cols=opt.cli // pagina orizzontale A4
    ?[{t:"Cliente",w:105,k:"cli"},{t:"Lavoro",w:160},{t:"N° preventivo",w:72},{t:"Consegna",w:62},{t:"Scadenza pagamento",w:106},{t:"Note",w:182},{t:"Importo",w:75,r:1}]
    :[{t:"Lavoro",w:210},{t:"N° preventivo",w:80},{t:"Consegna",w:68},{t:"Scadenza pagamento",w:100},{t:"Note",w:224},{t:"Importo",w:80,r:1}];
  const cw=t=>(cols.find(k=>k.t===t)||{w:0}).w;'''),
 ('c="";y=800;','c="";y=TOP;'),
 ('''    const lines=pdfWrap(j.descrizione,fz,cols[0].w-10,0);
    const cl=opt.cli?pdfWrap(cliName(j.cliente),fz,cols[1].w-10,0):[];
    const h=Math.max(lines.length,cl.length)*12+8;''',
  '''    const lines=pdfWrap(j.descrizione,fz,cw("Lavoro")-10,0);
    const cl=opt.cli?pdfWrap(cliName(j.cliente),fz,cw("Cliente")-10,0):[];
    let nl=pdfWrap(String(j.note||"").trim(),8.5,cw("Note")-10,0).filter((l,i,a)=>l||i<a.length-1);if(nl.length>8){nl=nl.slice(0,8);nl[7]+="..."}
    const h=Math.max(lines.length,cl.length,nl.length*11/12)*12+8;'''),
 ('''      else if(k.t==="Scadenza pagamento"){const sc=scadOf(j);T(x,y,sc?fmtD(sc):"-",fz,0,sc?"":"0.6 0.62 0.65")}''',
  '''      else if(k.t==="Scadenza pagamento"){const sc=scadOf(j);T(x,y,sc?fmtD(sc):"-",fz,0,sc?"":"0.6 0.62 0.65")}
      else if(k.t==="Note")nl.forEach((l,i)=>T(x,y-i*11,l,8.5,0,"0.3 0.33 0.38"));'''),
 ('''  return pdfBuild(pages.map((p,i)=>p+`BT /F1 8 Tf 0.5 g ${M+W/2-20} 28 Td (${pdfEsc("Pagina "+(i+1)+" di "+pages.length)}) Tj ET\\n`))}''',
  '''  return pdfBuild(pages.map((p,i)=>p+`BT /F1 8 Tf 0.5 g ${M+W/2-20} 28 Td (${pdfEsc("Pagina "+(i+1)+" di "+pages.length)}) Tj ET\\n`),true)}'''),
]
for f in sys.argv[1:]:
    s=open(f,encoding="utf-8").read()
    for a,b in R:
        assert s.count(a)==1,(f,a[:70]); s=s.replace(a,b)
    open(f,"w",encoding="utf-8").write(s); print("ok",f)
