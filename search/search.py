import urllib.request,urllib.parse,json,re,time,csv,xml.etree.ElementTree as ET
def get(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'humanfloor-audit/1.0'}),timeout=60).read()
        except Exception as e: err=e; time.sleep(4)
    print('FAIL',u[:110],err); return None
hits={}
def add(src,q,doi,title,year,abs_,venue):
    k=re.sub(r'\W+','',(title or '').lower())[:90]
    if not k: return
    h=hits.setdefault(k,dict(title=re.sub(r'\s+',' ',title),doi=doi or '',year=year,venue=venue or '',abstract=re.sub(r'<[^>]+>|\s+',' ',abs_ or ''),src=set()))
    h['src'].add(src+':'+q); h['doi']=h['doi'] or doi or ''
human='("human experts" OR "expert chemists" OR "human chemists" OR "experienced chemists" OR "human-level" OR "expert-level" OR "graduate students" OR "trained chemists" OR "expert spectroscopists" OR "human performance")'
model='("deep learning" OR "machine learning" OR "neural network" OR "language model" OR "transformer" OR "artificial intelligence")'
E={'e1':f'TITLE_ABS:("structure elucidation" OR "structural elucidation" OR "spectral interpretation" OR "spectra interpretation") AND {human} AND {model}',
'e2':f'TITLE_ABS:("NMR" OR "nuclear magnetic resonance") AND TITLE_ABS:(chemists OR experts OR "human") AND TITLE_ABS:{model} AND ("elucidation" OR "assignment")',
'e3':f'TITLE_ABS:("mass spectrometry" OR "mass spectra" OR "MS/MS") AND TITLE_ABS:("compound identification" OR "molecular identification" OR "metabolite identification" OR "structure annotation") AND {human} AND {model}',
'e4':f'TITLE_ABS:("infrared" OR "Raman" OR "FTIR" OR "IR spectra") AND TITLE_ABS:(chemists OR "human experts" OR "expert-level" OR "human-level" OR "domain experts" OR spectroscopists) AND TITLE_ABS:{model}',
'e5':f'TITLE_ABS:("X-ray diffraction" OR "XRD") AND TITLE_ABS:("phase identification") AND TITLE_ABS:(human OR experts OR "expert-level") AND {model}'}
n={}
for k,q in E.items():
    q+=' AND (FIRST_PDATE:[2015-01-01 TO 2026-12-31])'; cur='*'; c=0
    while c<300:
        b=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query=q,format='json',resultType='core',pageSize=100,cursorMark=cur)))
        if not b: break
        j=json.loads(b); R=j['resultList']['result']; n[k]=j['hitCount']
        for r in R: add('epmc',k,r.get('doi'),r.get('title'),r.get('pubYear'),r.get('abstractText'),(r.get('journalInfo') or {}).get('journal',{}).get('title') or r.get('bookOrReportDetails',{}).get('publisher'))
        c+=len(R)
        if len(R)<100 or j.get('nextCursorMark')==cur: break
        cur=j['nextCursorMark']
AX={'a1':'abs:"structure elucidation" AND (abs:human OR abs:expert OR abs:chemists)','a2':'(abs:NMR OR abs:spectra OR abs:spectroscopy) AND (abs:"human experts" OR abs:"expert-level" OR abs:"human-level" OR abs:"human chemists" OR abs:"expert chemists") AND (abs:molecular OR abs:molecule OR abs:chemical)',
'a3':'abs:"mass spectrometry" AND (abs:"human experts" OR abs:"expert-level" OR abs:"human-level")','a4':'(abs:"X-ray diffraction" OR abs:XRD) AND (abs:"human experts" OR abs:"expert-level" OR abs:"human-level")'}
ns={'a':'http://www.w3.org/2005/Atom'}
for k,q in AX.items():
    b=get('https://export.arxiv.org/api/query?'+urllib.parse.urlencode(dict(search_query=q,max_results=200))); time.sleep(3)
    if not b: continue
    es=ET.fromstring(b).findall('a:entry',ns); n[k]=len(es)
    for e in es: add('arxiv',k,'arXiv:'+e.find('a:id',ns).text.split('/abs/')[-1],e.find('a:title',ns).text,e.find('a:published',ns).text[:4],e.find('a:summary',ns).text,'arXiv')
OA={'o1':'"structure elucidation" AND ("human experts" OR "human chemists" OR "expert chemists" OR "expert-level" OR "human-level") AND ("machine learning" OR "deep learning" OR "language model")',
'o2':'(spectra OR spectroscopy) AND ("human chemists" OR "expert chemists" OR "human experts" OR "expert-level") AND ("neural network" OR "deep learning" OR "language model") AND (molecule OR compound)'}
for k,q in OA.items():
    for pg in(1,2):
        b=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':f'title_and_abstract.search:{q},from_publication_date:2015-01-01','per-page':200,'page':pg}))
        if not b: break
        j=json.loads(b); n[k]=j['meta']['count']
        for r in j['results']:
            inv=r.get('abstract_inverted_index') or {}; w=sorted((p,t) for t,ps in inv.items() for p in ps)
            add('oa',k,(r.get('doi') or '').replace('https://doi.org/',''),r.get('title'),r.get('publication_year'),' '.join(t for _,t in w),((r.get('primary_location') or {}).get('source') or {}).get('display_name'))
        if len(j['results'])<200: break
json.dump([dict(h,src=sorted(h['src'])) for h in hits.values()],open('hits_raw.json','w'),ensure_ascii=False,indent=0)
print('hit counts',n,'unique',len(hits))
