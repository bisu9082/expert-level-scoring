"""Extended search (PROTOCOL change 2): no human terms in the query; full texts scanned afterwards."""
import json,re,urllib.request,urllib.parse,time,xml.etree.ElementTree as ET
from search_util import get
H={}
def key(t): return re.sub(r'\W+','',re.sub(r'<[^>]+>|&\w+;','',t or '').lower())[:90]
def add(src,title,year,doi='',pmcid='',arxiv='',abs_='',typ=''):
    k=key(title)
    if not k: return
    h=H.setdefault(k,dict(title=re.sub(r'\s+',' ',title),year=str(year),doi='',pmcid='',arxiv='',abstract='',type='',src=[]))
    for a,b in(('doi',doi),('pmcid',pmcid),('arxiv',arxiv),('abstract',re.sub(r'<[^>]+>|\s+',' ',abs_ or '')),('type',typ)): h[a]=h[a] or (b or '')
    if src not in h['src']: h['src'].append(src)
ai='("deep learning" OR "machine learning" OR "neural network" OR "neural networks" OR "language model" OR "language models" OR "transformer" OR "artificial intelligence" OR "contrastive learning" OR "diffusion model" OR "agent" OR "agentic")'
T=lambda s:f'TITLE_ABS:{s}'
E={'p1':f'{T(ai)} AND {T("(\"structure elucidation\" OR \"structural elucidation\" OR \"molecular elucidation\" OR \"molecular structure identification\" OR \"structure determination from spectra\")")} AND {T("(NMR OR \"mass spectrometry\" OR \"mass spectra\" OR infrared OR Raman OR spectra OR spectroscopy OR spectroscopic)")}',
'p2':f'{T(ai)} AND {T("(\"MS/MS\" OR \"tandem mass\" OR \"mass spectra\" OR \"mass spectrum\")")} AND {T("(\"metabolite annotation\" OR \"molecule identification\" OR \"molecular identification\" OR \"compound identification\" OR \"structure annotation\" OR \"metabolite identification\" OR \"small molecule identification\" OR \"de novo molecular\" OR \"de novo structure\")")}',
'p3':f'{T(ai)} AND {T("(infrared OR FTIR OR \"FT-IR\" OR Raman OR \"IR spectra\" OR \"IR spectrum\")")} AND {T("(\"functional group\" OR \"functional groups\" OR \"molecular structure\" OR \"molecular structures\" OR \"chemical identification\" OR \"compound identification\" OR \"substance identification\")")}',
'p4':f'{T(ai)} AND {T("(NMR OR \"nuclear magnetic resonance\")")} AND {T("(\"small molecule\" OR \"small molecules\" OR \"organic molecules\" OR \"organic compounds\" OR \"natural products\")")} AND {T("(assignment OR elucidation OR identification OR verification OR structure)")}',
'p5':f'{T(ai)} AND {T("(\"seized drugs\" OR \"illicit drugs\" OR \"new psychoactive substances\" OR \"novel psychoactive substances\" OR \"chemical warfare\" OR explosives)")} AND {T("(identification OR classification)")} AND {T("(spectra OR spectrometry OR spectroscopy)")}',
'p6':f'{T(ai)} AND {T("(\"X-ray diffraction\" OR XRD)")} AND {T("(\"phase identification\")")}'}
log={}
for k,q in E.items():
    q+=' AND (FIRST_PDATE:[2015-01-01 TO 2026-12-31])'; cur='*'; c=0
    while c<3000:
        b=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query=q,format='json',resultType='core',pageSize=200,cursorMark=cur)))
        if not b: break
        j=json.loads(b); R=j['resultList']['result']; log['epmc_'+k]=j['hitCount']
        for r in R: add('epmc_'+k,r.get('title'),r.get('pubYear'),r.get('doi'),r.get('pmcid'),'',r.get('abstractText'),';'.join((r.get('pubTypeList') or {}).get('pubType',[])))
        c+=len(R)
        if len(R)<200 or j.get('nextCursorMark')==cur: break
        cur=j['nextCursorMark']
ns={'a':'http://www.w3.org/2005/Atom'}
AX={'x1':'(abs:"structure elucidation" OR abs:"structural elucidation" OR abs:"molecular elucidation") AND (abs:NMR OR abs:spectra OR abs:spectroscopic OR abs:spectroscopy OR abs:"mass spectrometry")',
'x2':'(abs:"tandem mass" OR abs:"MS/MS" OR abs:"mass spectra") AND (abs:"molecule" OR abs:"molecular" OR abs:"metabolite") AND (abs:identification OR abs:annotation OR abs:"de novo" OR abs:retrieval) AND (cat:cs.LG OR cat:cs.AI OR cat:q-bio.QM OR cat:physics.chem-ph OR cat:cs.CL OR cat:q-bio.BM)',
'x3':'(abs:infrared OR abs:Raman) AND (abs:"functional group" OR abs:"molecular structure" OR abs:"molecular structures" OR abs:"structure elucidation") AND (abs:learning OR abs:neural OR abs:transformer OR abs:"language model")',
'x4':'(abs:NMR) AND (abs:molecule OR abs:molecular) AND (abs:learning OR abs:neural OR abs:transformer OR abs:"language model" OR abs:agent) AND (cat:cs.LG OR cat:cs.AI OR cat:physics.chem-ph OR cat:cs.CL)',
'x5':'(abs:"X-ray diffraction" OR abs:XRD) AND abs:"phase identification" AND (abs:learning OR abs:neural)'}
for k,q in AX.items():
    st=0
    while st<600:
        b=get('https://export.arxiv.org/api/query?'+urllib.parse.urlencode(dict(search_query=q,start=st,max_results=200))); time.sleep(3)
        if not b: break
        root=ET.fromstring(b); es=root.findall('a:entry',ns); log['arxiv_'+k]=int(root.find('{http://a9.com/-/spec/opensearch/1.1/}totalResults').text)
        for e in es:
            y=e.find('a:published',ns).text[:4]
            if int(y)>=2015: add('arxiv_'+k,e.find('a:title',ns).text,y,'','',re.sub(r'v\d+$','',e.find('a:id',ns).text.split('/abs/')[-1]),e.find('a:summary',ns).text)
        st+=200
        if len(es)<200: break
OA={'o1':'("structure elucidation" OR "structural elucidation") AND (NMR OR spectra OR spectroscopy OR "mass spectrometry") AND ("deep learning" OR "machine learning" OR "neural network" OR "language model" OR transformer)',
'o2':'(spectra OR spectroscopy OR NMR OR infrared) AND ("human chemists" OR "expert chemists" OR "human experts" OR "expert-level" OR "human-level") AND ("neural network" OR "deep learning" OR "language model" OR "machine learning") AND (molecule OR compound OR molecular)'}
for k,q in OA.items():
    for pg in range(1,9):
        b=get('https://api.openalex.org/works?'+urllib.parse.urlencode({'filter':f'title_and_abstract.search:{q},from_publication_date:2015-01-01','per-page':100,'page':pg}))
        if not b: break
        j=json.loads(b); log['oa_'+k]=j['meta']['count']
        for r in j['results']:
            inv=r.get('abstract_inverted_index') or {}; a=' '.join(t for _,t in sorted((p,t) for t,ps in inv.items() for p in ps)); d=(r.get('doi') or '').replace('https://doi.org/','')
            ax=re.search(r'arxiv\.(\d{4}\.\d{4,5})',d,re.I); pm=((r.get('ids') or {}).get('pmcid') or ''); pm=re.search(r'PMC\d+',pm); add('oa_'+k,r.get('title'),r.get('publication_year'),d,pm[0] if pm else '',ax[1] if ax else '',a,r.get('type'))
        if len(j['results'])<100: break
for f in('hits_raw.json','hits_full.json'):
    for h in json.load(open(f)):
        d=h.get('doi') or ''; ax=re.search(r'(?:arXiv:|arxiv\.)(\d{4}\.\d{4,5})',d,re.I); add('round1',h['title'],h.get('year'),'' if d.startswith('arXiv') else d,h.get('pmcid'),ax[1] if ax else '',h.get('abstract'))
json.dump(list(H.values()),open('hits_r2.json','w'),ensure_ascii=False,indent=0); json.dump(log,open('search3_log.json','w'),indent=1)
print(log); print('unique',len(H),'with pmcid',sum(bool(h['pmcid']) for h in H.values()),'arxiv',sum(bool(h['arxiv']) for h in H.values()),'neither',sum(not h['pmcid'] and not h['arxiv'] for h in H.values()))
