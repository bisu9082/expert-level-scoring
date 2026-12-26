import json,re,urllib.request,urllib.parse,time,concurrent.futures as cf
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'humanfloor-audit/1.0'}),timeout=60).read()
        except Exception as e: err=e; time.sleep(3)
    print('FAIL',u[:100],err)
out={}
# full text, Europe PMC (OA + preprints)
hs='("human chemists" OR "expert chemists" OR "experienced chemists" OR "trained chemists" OR "PhD chemists" OR "chemistry students" OR "human experts" OR "human baseline" OR "human-level" OR "expert-level")'
Q={'f1':f'("structure elucidation" OR "molecular elucidation") AND ("NMR" OR "infrared" OR "mass spectr*") AND {hs} AND ("transformer" OR "language model" OR "neural network") AND ("top-1" OR "Tanimoto" OR "SMILES")',
'f2':f'("functional group") AND ("infrared" OR "FTIR") AND {hs} AND ("neural network" OR "deep learning") AND ("human chemists" OR "expert chemists" OR "chemistry students" OR "human baseline")',
'f3':f'("MS/MS" OR "tandem mass") AND ("structure annotation" OR "compound identification") AND ("human expert" OR "manual annotation by experts" OR "expert annotation") AND ("SMILES" OR "Tanimoto") AND ("neural network" OR "transformer")'}
for k,q in Q.items():
    b=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query=q+' AND (FIRST_PDATE:[2015-01-01 TO 2026-12-31])',format='json',resultType='lite',pageSize=200)))
    j=json.loads(b); print(k,j['hitCount'])
    for r in j['resultList']['result']: out[re.sub(r'\W+','',r['title'].lower())[:90]]=dict(title=r['title'],year=r.get('pubYear'),doi=r.get('doi'),pmcid=r.get('pmcid'),src=k,id=r.get('id'),source=r.get('source'))
# citations of seeds
for d in('10.26434/chemrxiv-2025-q80r9','10.1038/s41467-026-73846-y','10.1021/acscentsci.4c01132','10.1021/acs.analchem.5c01460','10.48550/arxiv.2311.06456'):
    b=get('https://api.openalex.org/works/doi:'+d)
    if not b: continue
    w=json.loads(b); i=w['id'].split('/')[-1]; c=json.loads(get(f'https://api.openalex.org/works?filter=cites:{i}&per-page=200&select=title,doi,publication_year'))
    print(d,c['meta']['count'])
    for r in c['results']:
        if r['title']: out.setdefault(re.sub(r'\W+','',r['title'].lower())[:90],dict(title=r['title'],year=r['publication_year'],doi=(r['doi'] or '').replace('https://doi.org/',''),src='cites '+d))
json.dump(list(out.values()),open('hits_full.json','w'),ensure_ascii=False)
print(len(out))
# keyword-in-context from PMC full texts
pat=re.compile(r'[^.]{0,160}\b(human (chemists|experts|baseline|performance|participants|evaluators|subjects)|expert chemists|experienced chemists|trained chemists|PhD (chemists|students|candidates)|graduate students|human-level|expert-level)\b[^.]{0,200}',re.I)
def ctx(h):
    if not h.get('pmcid'): return h,[]
    b=get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{h['pmcid']}/fullTextXML")
    if not b: return h,None
    t=b.decode('utf8','ignore'); t=t.split('<ref-list')[0]; t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'\s+',' ',t)
    c=[m.group(0).strip() for m in pat.finditer(t)]
    return h,[x for x in c if re.search(r'\d|outperform|compar|surpass|par with|level',x)]
with cf.ThreadPoolExecutor(4) as ex: R=list(ex.map(ctx,out.values()))
json.dump([dict(h,ctx=c) for h,c in R],open('hits_full_ctx.json','w'),ensure_ascii=False,indent=0)
chem=re.compile(r'spectr|NMR|elucid|molecul|infrared|raman|mass|chem|diffraction',re.I)
for h,c in R:
    if chem.search(h['title']): print('-',h['year'],h['doi'],'|',h['title'][:105],'|','NOFT' if not h.get('pmcid') else (' // '.join(x[-300:] for x in (c or [])[:2]) or '.'))
