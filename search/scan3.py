"""Topic pre-filter, then full-text scan for human-comparison wording."""
import json,re,subprocess,os,concurrent.futures as cf,time
from search_util import get
D='../data/src/audit_r2/'; os.makedirs(D,exist_ok=True)
H=json.load(open('hits_r2.json'))
A=re.compile(r'learning|neural|language model|transformer|artificial intelligence|\bLLM|\bAI\b|agent|diffusion|\bCNN\b|generative|chatgpt|gpt-',re.I)
S=re.compile(r'NMR|nuclear magnetic|mass spect|MS/MS|tandem mass|infrared|FTIR|FT-IR|raman|spectr|diffraction|XRD',re.I)
I=re.compile(r'elucidat|identif|annotat|assign|functional group|molecular structure|structure (?:prediction|determination|generation|retrieval|verification)|de novo|interpret|recogni|puzzle|unknown',re.I)
C=re.compile(r'molecul|compound|chemical|metabolite|substance|drug|phase|mineral|natural product|functional group|polymer|explosive|agent',re.I)
X=re.compile(r'\b(review|perspective|survey|advances in|recent progress|editorial|roadmap|overview)\b',re.I)
N=re.compile(r'tumou?r|cancer|patient|diagnos|clinical|bacteri|pathogen|tissue|\bcell|protein structure|peptide|proteom|glyc|galax|stellar|remote sensing|hyperspectral|soil|food|wheat|meat|\bmilk|MRI|imaging|radiolog|catalyst|batter|perovskite|nanoparticle|geopolymer|concrete|biochar|adsor|wastewater|crop|fruit|tea\b|wine|honey|virus|serum|plasma|blood|urine|forest|leaf|seed',re.I)
def topic(h):
    t=h['title']+' '+h['abstract']; 
    if 'round1' in h['src'] and len(h['src'])==1 and not h['abstract']: return bool(S.search(t) and (A.search(t) or I.search(t)))
    return bool(A.search(t) and S.search(t) and I.search(t) and C.search(t))
for h in H:
    h['rev']=bool(X.search(h['title']) or 'review' in h['type'].lower()); h['topic']=topic(h); h['narrow']=h['topic'] and not h['rev'] and not N.search(h['title'])
K=[h for h in H if h['narrow']]
print('records',len(H),'topic',sum(h['topic'] for h in H),'not review',sum(h['topic'] and not h['rev'] for h in H),'kept after title exclusions',len(K))
hum=r'(?:human|chemist|chemists|expert|experts|analyst|analysts|student|students|spectroscopist|spectroscopists|researchers|specialists|annotators|participants|volunteers|professionals|operators|examiners|scientists)'
lev=re.compile(r'\b(?:human|expert|chemist|graduate|PhD|superhuman|super-human)[- ]?(?:level|parity|like accuracy|baseline|performance|accuracy)\b|\bsuperhuman\b',re.I)
cmp=re.compile(r'(?:outperform|surpass|exceed|beat|better than|superior to|on par with|comparable to|comparable with|match(?:es|ed|ing)?|rival|compared? (?:to|with|against)|versus|than)[^.]{0,70}\b'+hum+r'\b|\b'+hum+r'\b[^.]{0,60}(?:achieved|solved|scored|obtained|reached|correctly|accuracy of|were asked|were given|were recruited)',re.I)
def text(h):
    f=D+re.sub(r'\W','_',h['arxiv'] or h['pmcid'])+'.txt'
    if os.path.exists(f): return open(f).read()
    if h['pmcid'] and not h['arxiv']:
        b=get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{h['pmcid']}/fullTextXML",2,True)
        if not b: return None
        t=b.decode('utf8','ignore').split('<ref-list')[0]; t=re.sub(r'<[^>]+>',' ',t)
    else:
        b=get('https://arxiv.org/pdf/'+h['arxiv'],2,True); time.sleep(.5)
        if not b or b[:4]!=b'%PDF': return None
        p=f[:-4]+'.pdf'; open(p,'wb').write(b); t=subprocess.run(['pdftotext',p,'-'],capture_output=True,text=True).stdout; os.remove(p); t=re.sub(r'-\n','',t); m=[x.start() for x in re.finditer(r'\n(?:References|REFERENCES|Bibliography)\b',t)]
        if m and m[0]>len(t)*.3: t=t[:m[0]]+' [[APPENDIX]] '+(t[m[0]:] if len(t)>m[0] else '')
    t=re.sub(r'\s+',' ',t); open(f,'w').write(t); return t
def work(h):
    t=text(h) if (h['pmcid'] or h['arxiv']) else None; ft=bool(t and len(t)>4000); s=(t if ft else '')+' '+h['title']+'. '+h['abstract']
    sen=[x for x in re.split(r'(?<=[.!?]) (?=[A-Z\[(])',s) if len(x)<900 and (lev.search(x) or cmp.search(x))]
    return dict(h,fulltext=ft,sent=list(dict.fromkeys(sen)))
PF=set(json.load(open('prefilter3.json')))
def key(t): return re.sub(r'\W+','',re.sub(r'<[^>]+>|&\w+;','',t or '').lower())[:90]
if __name__=='__main__':
    K=[h for h in H if h['topic'] and not h['rev'] and (h['arxiv'] or key(h['title']) in PF or not h['pmcid'])]
    for h in K:
        if h['pmcid'] and key(h['title']) not in PF and not h['arxiv']: h['pmcid']=''
    print('to fetch: pmc',sum(bool(h['pmcid']) and key(h['title']) in PF for h in K),'arxiv',sum(bool(h['arxiv']) for h in K),'abstract only',sum(not h['pmcid'] and not h['arxiv'] for h in K),flush=True)
    with cf.ThreadPoolExecutor(8) as ex: R=list(ex.map(work,K))
    json.dump(R,open('scan_r2.json','w'),ensure_ascii=False,indent=0)
    print('full text read',sum(r['fulltext'] for r in R),'abstract only',sum(not r['fulltext'] for r in R),'with human wording',sum(bool(r['sent']) for r in R))
