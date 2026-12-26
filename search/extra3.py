"""Citations of the eight papers plus OpenAlex full-text search."""
import json,re,urllib.parse
from search_util import get
H={re.sub(r'\W+','',re.sub(r'<[^>]+>|&\w+;','',h['title']).lower())[:90] for h in json.load(open('hits_r2.json'))}
new={}; log={}
def take(j,s):
    for r in j['results']:
        k=re.sub(r'\W+','',re.sub(r'<[^>]+>','',r.get('title') or '').lower())[:90]
        if k and k not in H: 
            inv=r.get('abstract_inverted_index') or {}; new.setdefault(k,dict(title=r['title'],year=r['publication_year'],doi=(r['doi'] or '')[16:],abstract=' '.join(t for _,t in sorted((p,t) for t,ps in inv.items() for p in ps)),type=r.get('type'),src=[]))['src'].append(s)
sel='&select=title,doi,publication_year,abstract_inverted_index,type'
for d in '10.26434/chemrxiv-2025-q80r9 10.1038/s41467-026-73846-y 10.1021/acs.analchem.5c01460 10.1021/acs.jcim.5c00430 10.48550/arxiv.2311.06456 10.52202/079017-4281 10.48550/arxiv.2608.14720 10.48550/arxiv.2607.19406 10.1021/acs.jcim.6c00481 10.1038/s41557-025-01815-x'.split():
    b=get('https://api.openalex.org/works/doi:'+d)
    if not b: continue
    i=json.loads(b)['id'].split('/')[-1]; pg=1
    while pg<8:
        j=json.loads(get(f'https://api.openalex.org/works?filter=cites:{i}&per-page=100&page={pg}'+sel) or '{"results":[],"meta":{"count":0}}'); log['cites '+d]=j['meta']['count']; take(j,'cites '+d)
        if len(j['results'])<100: break
        pg+=1
for k,q in {'ft1':'"structure elucidation" AND ("human chemists" OR "expert chemists" OR "experienced chemists" OR "chemistry students") AND ("language model" OR "deep learning")','ft2':'("functional group" AND "infrared") AND ("human chemists" OR "expert chemists" OR "experienced chemists" OR spectroscopists) AND ("neural network")','ft3':'("mass spectra") AND ("human experts" OR "expert chemists" OR "human analysts" OR "experienced analysts") AND ("neural network" OR "deep learning") AND (SMILES OR "compound identification")'}.items():
    for pg in range(1,5):
        b=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':f'fulltext.search:{q},from_publication_date:2015-01-01','per-page':100,'page':pg})+sel)
        if not b: break
        j=json.loads(b); log[k]=j['meta']['count']; take(j,k)
        if len(j['results'])<100: break
A=re.compile(r'learning|neural|language model|transformer|artificial intelligence|LLM|\bAI\b|agent|generative|benchmark',re.I); S=re.compile(r'NMR|magnetic resonance|mass spect|MS/MS|infrared|FTIR|raman|spectr|diffraction|structure elucidation|structural elucidation',re.I); X=re.compile(r'review|survey|perspective',re.I)
K=[h for h in new.values() if A.search(h['title']+h['abstract']) and S.search(h['title']+' '+h['abstract'])]
print(log,'new',len(new),'topical',len(K)); json.dump(dict(log=log,records=list(new.values())),open('hits_r2_extra.json','w'),ensure_ascii=False,indent=0)
hum=re.compile(r'chemist|human|expert|analyst|student|spectroscopist',re.I)
for h in K: print(h['year'],h['doi'],'|',h['title'][:120],'|',(' '.join(x for x in re.split(r'(?<=[.!?]) ',h['abstract']) if hum.search(x)))[:220])
