"""Which integer score sets reproduce a reported mean and SD? (humans, k correct out of n)"""
import itertools,statistics as st
def rec(name,people,n,mean,sd,tol=.03):
    for lab,f in(('sample SD',st.stdev),('population SD',st.pstdev)):
        s=[c for c in itertools.combinations_with_replacement(range(n+1),people) if abs(100*sum(c)/people/n-mean)<=tol and abs(f([100*x/n for x in c])-sd)<=tol]
        print(name,lab,s)
rec('31P top-1',2,7,35.71,10.09); rec('31P top-5',2,7,49.99,10.10)
rec('IBM top-1',3,16,62.50,5.10); rec('IBM top-2',3,16,77.08,2.95); rec('IBM top-5',3,16,79.17,5.89)
