"""UNODC, seven rounds: one row per laboratory and target, with the isomer level of a wrong report. Run from data/ after ice_isomers.py. Laboratory rows are not redistributed."""
import csv,os
s=open('../code/ice_rounds.py',encoding='utf-8').read(); g={}; exec(s[:s.index('def est')],g); A,U,bad=g['A'],g['U'],g['bad']
TARGET={('2024-2',1):'MDMA',('2024-2',3):'Ethylnorpentylone',('2025-1',4):'3-MMC'}  # target that a formula match belongs to
POSITIONAL={'4-MMC','2-MMC'}; FORMULA={'Methedrone','N,N-Dimethylpentylone'}
iso={}; fp={}
for r in csv.DictReader(open('ice_all_fp_coded.csv',encoding='utf-8')):
    k=(r['round'],int(r['sample']),r['lab']); names={r['reported']} if r['reported'] in FORMULA else {p.strip() for p in r['reported'].split(',')}; lv=0
    if r['isomer']=='1': lv=2 if names&POSITIONAL else 1; iso[k+(TARGET[k[:2]],)]=lv
    fp.setdefault(k,[]).append(lv if lv and names<=POSITIONAL|FORMULA else 0)  # 0 stays a false positive at every isomer level
w=csv.writer(open('ice_status.csv','w',newline='')); w.writerow(['round','lab','sample','target','status','isomer_level','fp_exact','fp_if_positional_ok','fp_if_formula_ok'])
for r,x,d in A:
    for l in sorted(U[r]):
        f=fp.get((r,x,l),[]); w.writerow([r,l,x,d,{'neg':'miss','anp':'not run'}.get(bad.get((r,x,d,l)),'found'),{0:'none',1:'formula',2:'positional'}[iso.get((r,x,l,d),0)],int(bool(f)),int(any(v<2 for v in f)),int(any(v<1 for v in f))])
