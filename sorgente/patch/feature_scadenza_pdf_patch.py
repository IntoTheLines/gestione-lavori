# PDF/Excel Pagamenti: colonna "Scadenza" (scadenza del pagamento) al posto di "Pagamento".
import sys
R=[('{t:"Pagamento",w:62}','{t:"Scadenza",w:62}'),('{t:"Pagamento",w:72}','{t:"Scadenza",w:72}'),
 ('else if(k.t==="Pagamento"){const pg=pagStato(j)===2;T(x,y,j.dataPagamento?fmtD(j.dataPagamento):(pg?"pagato":"-"),fz,0,!j.dataPagamento&&!pg?"0.6 0.62 0.65":"")}',
  'else if(k.t==="Scadenza"){const sc=scadOf(j);T(x,y,sc?fmtD(sc):"-",fz,0,sc?"":"0.6 0.62 0.65")}'),
 ('"Data consegna","Data pagamento","Importo (€)"','"Data consegna","Scadenza pagamento","Data pagamento","Importo (€)"'),
 ('j.consegna?fmtD(j.consegna):"",j.dataPagamento?fmtD(j.dataPagamento):"",num(j.importo)','j.consegna?fmtD(j.consegna):"",scadOf(j)?fmtD(scadOf(j)):"",j.dataPagamento?fmtD(j.dataPagamento):"",num(j.importo)')]
for f in sys.argv[1:]:
    s=open(f,encoding="utf-8").read()
    for a,b in R:
        assert s.count(a)==1,(f,a[:60]); s=s.replace(a,b)
    open(f,"w",encoding="utf-8").write(s); print("ok",f)
