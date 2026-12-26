import urllib.request,time
def get(u,n=3,quiet=False):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'humanfloor-audit/1.0'}),timeout=60).read()
        except Exception as e: err=e; time.sleep(4*(i+1))
    if not quiet: print('FAIL',u[:110],err)
