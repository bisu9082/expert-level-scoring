"""SECS (Nat. Commun. 2026): per-person scores released by the authors in notebooks/challenge_plots.ipynb (20 tasks)."""
from statistics import mean; from math import comb
H=[('postdoc',9),('postdoc',8),('not stated',5),('PhD student',4),('PhD student',3),('PhD student',2)]; M=6;n=20
def show(l,v): print(f'{l:34s} humans {100*mean(v)/n:5.1f}%  model {100*M/n:.0f}%  gap {100*(M-mean(v))/n:+.1f} points')
show('all six',[s for _,s in H]); show('two postdocs',[s for g,s in H if g=='postdoc']); show('three PhD students',[s for g,s in H if g=='PhD student']); show('best person',[9])
print('people beaten by the model',sum(M>s for _,s in H),'of',len(H))
