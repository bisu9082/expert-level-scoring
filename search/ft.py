import json,re,subprocess,urllib.request,time,os
D='../data/src/audit_ft/'
ids=set('2607.19406 2608.14720 2311.06456 2611.07133 2612.28288 2612.15588 2607.26164 2611.34334 2508.08441 2606.20756 2608.27286 2608.16082 2602.08752 2508.16112 2507.06853 2512.19733 2505.07735 2410.14719 2407.17492 2605.18791 2508.01188 2611.03308 1811.07886 2612.13505 2510.23746 2505.18181 2610.12522 2610.17183 2609.14360'.split())
other={'molpuzzle':'https://proceedings.neurips.cc/paper_files/paper/2024/file/f2b9e8e7a36d43ddfd3d55113d56b1e0-Paper-Datasets_and_Benchmarks_Track.pdf','ibm':'https://openreview.net/pdf/d0fe82aebbb289fe4919d44b1fc7d3a55de91718.pdf','chefnmr2':'https://www.biorxiv.org/content/10.64898/2026.10.29.762711v1.full.pdf','nmragent_rs':'https://www.researchsquare.com/article/rs-10343432/v1.pdf','p31':'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:10.1021/acs.analchem.5c01460&format=json'}
def dl(n,u):
    f=D+n+'.pdf'
    if not os.path.exists(f):
        try: open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 humanfloor-audit'}),timeout=60).read())
        except Exception as e: print('DLFAIL',n,str(e)[:80]); return None
        time.sleep(1)
    if open(f,'rb').read(4)!=b'%PDF': print('NOTPDF',n); return None
    return re.sub(r'\s+',' ',subprocess.run(['pdftotext',f,'-'],capture_output=True,text=True).stdout)
pat=re.compile(r'[^.]{0,200}\b(human (chemists?|experts?|baselines?|performance|participants|evaluators|level|accuracy)|human-level|expert-level|expert chemists?|experienced chemists?|trained chemists?|PhD (chemists|students|candidates)|graduate students?|undergraduate|domain experts?|volunteers|chemists (achiev|solved|were|with))\b[^.]{0,260}',re.I)
for n,u in [(i,'https://arxiv.org/pdf/'+i) for i in sorted(ids)]+[(k,v) for k,v in other.items() if k!='p31']:
    t=dl(n,u)
    if t is None: continue
    t=re.split(r'\bReferences\b(?=.{0,40}\[?1)',t)[0] if len(re.split(r'\bReferences\b(?=.{0,40}\[?1)',t)[0])>8000 else t
    c=[m.group(0).strip() for m in pat.finditer(t)]
    s=[x for x in c if re.search(r'\d+ ?%|\b0\.\d|outperform|surpass|par with|comparable|recruit|match(es|ing)?|human-level|expert-level|participants',x,re.I)]
    print(f'\n## {n} | {t[:90]} | n={len(c)}/{len(s)}'); 
    for x in s[:6]: print('  *',x[:430])
