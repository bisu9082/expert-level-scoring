"""Mechanical rule, set after the false-positive lists had been read: a false positive is an 'isomer' if its molecular formula equals that of a target in the same sample.
Formulas are computed with RDKit from the SMILES listed below; '?' = not resolved."""
import csv,json,re,time,urllib.request,urllib.parse,sys
T={('2022-1','1'):['cocaine'],('2022-1','2'):['MDMA'],('2022-1','3'):['MDPV'],('2022-1','4'):['fentanyl','heroin'],('2022-2','1'):['methamphetamine'],('2022-2','2'):['heroin'],('2022-2','3'):['dronabinol'],('2022-2','4'):['etizolam'],
('2023-1','1'):['cocaine'],('2023-1','2'):['methamphetamine'],('2023-1','3'):['ketamine'],('2023-1','4'):['N-ethylpentylone'],('2023-2','1'):['heroin'],('2023-2','2'):['MDMA','ketamine'],('2023-2','3'):['lidocaine','procaine'],('2023-2','4'):['amphetamine'],
('2024-1','1'):['methamphetamine','ketamine'],('2024-1','2'):['cocaine'],('2024-1','3'):['etizolam'],('2024-1','4'):['MDPV'],('2024-2','1'):['MDMA'],('2024-2','2'):['heroin'],('2024-2','3'):['N-ethylpentylone'],('2024-2','4'):['alprazolam'],
('2025-1','1'):['cocaine'],('2025-1','2'):['MDMA'],('2025-1','3'):['heroin','fentanyl'],('2025-1','4'):['3-methylmethcathinone']}
syn={'metamfetamine':'methamphetamine','amfetamine':'amphetamine','ephylone':'N-ethylpentylone','n-ethylnorpentylone':'N-ethylpentylone','delta-9-thc':'dronabinol','thc':'dronabinol','cbd':'cannabidiol','cbn':'cannabinol','4-mmc':'mephedrone','2-mmc':'2-methylmethcathinone','3-mmc':'3-methylmethcathinone','alpha-pvp':'alpha-PVP','α-pyrrolidinovalerophenone':'alpha-PVP','3,4-methylenedioxypyrovalerone':'MDPV','n,n-dimethylpentylone':'dipentylone','mddma':'N,N-dimethyl-3,4-methylenedioxyamphetamine','mdpea':'3,4-methylenedioxyphenethylamine','diacetylmorphine':'heroin'}
from rdkit import Chem; from rdkit.Chem.rdMolDescriptors import CalcMolFormula
MD='c1ccc2OCOc2c1'
S={'cocaine':'COC(=O)C1C(OC(=O)c2ccccc2)CC2CCC1N2C','norcocaine':'COC(=O)C1C(OC(=O)c2ccccc2)CC2CCC1N2','tropacocaine':'CN1C2CCC1CC(OC(=O)c1ccccc1)C2','benzoylecgonine':'OC(=O)C1C(OC(=O)c2ccccc2)CC2CCC1N2C',
'mdma':'CNC(C)Cc1ccc2OCOc2c1','n-methyl-2,3-methylenedioxyamphetamine':'CNC(C)Cc1cccc2OCOc12','tenamphetamine':'NC(C)Cc1ccc2OCOc2c1','n,n-dimethyl-3,4-methylenedioxyamphetamine':'CN(C)C(C)Cc1ccc2OCOc2c1','3,4-methylenedioxyphenethylamine':'NCCc1ccc2OCOc2c1',
'mdpv':'CCCC(N1CCCC1)C(=O)c1ccc2OCOc2c1','mdpbp':'CCC(N1CCCC1)C(=O)c1ccc2OCOc2c1','mdppp':'CC(N1CCCC1)C(=O)c1ccc2OCOc2c1','alpha-pvp':'CCCC(N1CCCC1)C(=O)c1ccccc1',
'n-ethylpentylone':'CCCC(NCC)C(=O)c1ccc2OCOc2c1','pentylone':'CCCC(NC)C(=O)c1ccc2OCOc2c1','dipentylone':'CCCC(N(C)C)C(=O)c1ccc2OCOc2c1','ethylone':'CC(NCC)C(=O)c1ccc2OCOc2c1','2,3-methylenedioxymethcathinone':'CC(NC)C(=O)c1cccc2OCOc12','n-acetyl-3,4-methylenedioxymethcathinone':'CC(N(C)C(C)=O)C(=O)c1ccc2OCOc2c1','2-(azetidin-lyl)-1-(benzo[d][1,3]dioxol-5-yl)butan-1-one':'CCC(N1CCC1)C(=O)c1ccc2OCOc2c1','4-methyl-alpha-ethylaminopentiophenone':'CCCC(NCC)C(=O)c1ccc(C)cc1',
'3-methylmethcathinone':'CNC(C)C(=O)c1cccc(C)c1','mephedrone':'CNC(C)C(=O)c1ccc(C)cc1','2-methylmethcathinone':'CNC(C)C(=O)c1ccccc1C','methedrone':'CNC(C)C(=O)c1ccc(OC)cc1','cathinone':'CC(N)C(=O)c1ccccc1',
'fentanyl':'CCC(=O)N(c1ccccc1)C1CCN(CCc2ccccc2)CC1','butyrylfentanyl':'CCCC(=O)N(c1ccccc1)C1CCN(CCc2ccccc2)CC1','2-methylfentanyl':'CCC(=O)N(c1ccccc1)C1CCN(CCc2ccccc2)C(C)C1','3-methylfentanyl':'CCC(=O)N(c1ccccc1)C1CCN(CCc2ccccc2)CC1C','furanylethylfentanyl':'CCC(=O)N(c1ccccc1)C1CCN(CCc2ccco2)CC1','m-fluoroisobutyrylfentanyl':'CC(C)C(=O)N(c1cccc(F)c1)C1CCN(CCc2ccccc2)CC1','3-methylbutyrylfentanyl':'CCCC(=O)N(c1ccccc1)C1CCN(CCc2ccccc2)CC1C','n-(2c-d)-fentanyl':'CCC(=O)N(c1ccccc1)C1CCN(CCc2cc(OC)c(C)cc2OC)CC1','n-(2c-c)-fentanyl':'CCC(=O)N(c1ccccc1)C1CCN(CCc2cc(OC)c(Cl)cc2OC)CC1',
'heroin':'CC(=O)Oc1ccc2CC3N(C)CCC45C(Oc1c24)C(OC(C)=O)C=CC35','mam':'CC(=O)Oc1ccc2CC3N(C)CCC45C(Oc1c24)C(O)C=CC35','hydromorphone':'CN1CCC23C4Oc5c(O)ccc(CC1C2CCC4=O)c53','morphine':'CN1CCC23C4Oc5c(O)ccc(CC1C2C=CC4O)c53','codeine':'CN1CCC23C4Oc5c(OC)ccc(CC1C2C=CC4O)c53','methorphan':'COc1ccc2CC3N(C)CCC4(CCCCC34)c2c1','dextromethorphan':'COc1ccc2CC3N(C)CCC4(CCCCC34)c2c1','noscapine':'CN1CCc2cc3OCOc3c(OC)c2C1C1OC(=O)c2c(OC)c(OC)ccc12','methadone':'CCC(=O)C(CC(C)N(C)C)(c1ccccc1)c1ccccc1',
'methamphetamine':'CNC(C)Cc1ccccc1','amphetamine':'NC(C)Cc1ccccc1','n,n-dimethylamphetamine':'CN(C)C(C)Cc1ccccc1','4-methylmethamphetamine':'CNC(C)Cc1ccc(C)cc1','2-methoxymethamphetamine':'CNC(C)Cc1ccccc1OC','phenethylamine':'NCCc1ccccc1','n-methylphenethylamine':'CNCCc1ccccc1','n-methyliminopropylbenzene':'CN=C(C)Cc1ccccc1','paredrine':'NC(C)Cc1ccc(O)cc1','octadrine':'CC(N)CCCC(C)C','3,5-dimethoxyamphetamine':'NC(C)Cc1cc(OC)cc(OC)c1','2c-b':'NCCc1cc(OC)c(Br)cc1OC','mescaline':'NCCc1cc(OC)c(OC)c(OC)c1','3,4-dimethyl-5-phenyloxazolidine':'CC1C(c2ccccc2)OCN1C','phendimetrazine':'CC1C(c2ccccc2)OCCN1C','fenethylline':'CC(Cc1ccccc1)NCCn1cnc2N(C)C(=O)N(C)C(=O)c12',
'dronabinol':'CCCCCc1cc(O)c2C3C=C(C)CCC3C(C)(C)Oc2c1','cannabidiol':'CCCCCc1cc(O)c(C2C=C(C)CCC2C(C)=C)c(O)c1','cannabinol':'CCCCCc1cc(O)c2c(c1)OC(C)(C)c1ccc(C)cc12',
'ketamine':'CNC1(CCCCC1=O)c1ccccc1Cl','etizolam':'CCc1cc2C(=NCc3nnc(C)n3c2s1)c1ccccc1Cl','alprazolam':'Cc1nnc2CN=C(c3ccccc3)c3cc(Cl)ccc3n12','triazolam':'Cc1nnc2CN=C(c3ccccc3Cl)c3cc(Cl)ccc3n12','chlormezanone':'CN1C(=O)CCS(=O)(=O)C1c1ccc(Cl)cc1',
'lidocaine':'CCN(CC)CC(=O)Nc1c(C)cccc1C','procaine':'CCN(CC)CCOC(=O)c1ccc(N)cc1','benzocaine':'CCOC(=O)c1ccc(N)cc1','mepivacaine':'CN1CCCCC1C(=O)Nc1c(C)cccc1C','caffeine':'Cn1cnc2N(C)C(=O)N(C)C(=O)c12','paracetamol':'CC(=O)Nc1ccc(O)cc1','phenacetin':'CCOc1ccc(NC(C)=O)cc1','levamisole':'C1CSC2=NC(CN12)c1ccccc1','atropine':'CN1C2CCC1CC(C2)OC(=O)C(CO)c1ccccc1','dicyclomine':'CCN(CC)CCOC(=O)C1(CCCCC1)C1CCCCC1','phenytoin':'O=C1NC(=O)C(N1)(c1ccccc1)c1ccccc1','pregabalin':'CC(C)CC(CN)CC(=O)O'}
C={}
def F(n):
    n=re.sub(r'\s+',' ',re.sub(r'-\s+','-',n)).strip().lower(); n={k.lower():v for k,v in syn.items()}.get(n,n).lower()
    C[n]=CalcMolFormula(Chem.MolFromSmiles(S[n])) if n in S else '?'+n
    return C[n]
rows=[]
for r in csv.DictReader(open('ice_all_fp.csv',encoding='utf-8')):
    t={F(x) for x in T[r['round'],r['sample']]}; s=r['reported']
    parts=[s] if re.search(r'\d,\d|N,N|\[',s) and s.count(', ')==0 else re.split(r',\s+',s)
    f=[(p,F(p)) for p in parts]; rows.append(dict(r,formulas='; '.join(f'{a}={b}' for a,b in f),isomer=int(any(b in t and b[0]!='?' for _,b in f))))
w=csv.DictWriter(open('ice_all_fp_coded.csv','w',encoding='utf-8'),rows[0]); w.writeheader(); w.writerows(rows)
assert not any(F(x)[0]=='?' for v in T.values() for x in v)
print('unresolved',sorted(k for k,v in C.items() if v[0]=='?')); print({x:F(x) for x in dict.fromkeys(sum(T.values(),[]))})
for r in rows:
    if r['isomer'] and r['round']!='2025-1': print('ISOMER',r['round'],r['sample'],r['lab'],r['formulas'])
print('2025-1 isomers',sum(r['isomer'] for r in rows if r['round']=='2025-1'),'by sample',[sum(r['isomer'] for r in rows if r['round']=='2025-1' and r['sample']==s) for s in '1234'])
