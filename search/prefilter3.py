"""Server-side full-text phrase filter in Europe PMC, same topic queries as search3.py."""
import json,re,urllib.parse
from search_util import get
src=open('search3.py').read(); g={}; exec(src[src.index('ai='):src.index('log={}')],g); E=g['E']
ph=['human-level','human level performance','expert-level','human performance','human experts','human expert','expert chemists','expert chemist','human chemists','human chemist','experienced chemists','experienced chemist','trained chemists','trained chemist','professional chemists','PhD chemists','organic chemists','analytical chemists','chemistry students','graduate students','undergraduate students','PhD students','human baseline','human accuracy','human analysts','human analyst','expert analysts','trained analysts','experienced analysts','experienced analyst','human operators','superhuman','spectroscopists','spectroscopist','human interpretation','human annotators','human participants','experienced spectroscopists','human specialists','human evaluation','human solvers']
Q='('+' OR '.join(f'"{p}"' for p in ph)+')'; keep={}; log={}
for k,q in E.items():
    cur='*'; full=q+' AND '+Q+' AND (FIRST_PDATE:[2015-01-01 TO 2026-12-31])'
    b=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query=q+' AND (IN_EPMC:y OR HAS_FT:y) AND (FIRST_PDATE:[2015-01-01 TO 2026-12-31])',format='json',resultType='idlist',pageSize=1))); log[k+'_fulltext']=json.loads(b)['hitCount'] if b else None
    while True:
        b=get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query=full,format='json',resultType='lite',pageSize=500,cursorMark=cur)))
        if not b: break
        j=json.loads(b); log[k+'_human']=j['hitCount']
        for r in j['resultList']['result']: keep[re.sub(r'\W+','',re.sub(r'<[^>]+>|&\w+;','',r.get('title') or '').lower())[:90]]=1
        if j.get('nextCursorMark') in(None,cur) or not j['resultList']['result']: break
        cur=j['nextCursorMark']
json.dump(list(keep),open('prefilter3.json','w')); json.dump(log,open('prefilter3_log.json','w')); print(log,len(keep))
