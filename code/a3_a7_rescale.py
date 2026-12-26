"""How one deleted molecule moves the reused human baseline (A3 -> A7), with a check of the copied spreads."""
import statistics as s
H={'top-1':(9,10,11),'top-2':(12,12,13),'top-5':(12,12,14)}
print('Human counts recovered from A3 Table 3 (three people, 16 molecules)')
A7={'top-1':(66.67,3.06),'top-2':(82.21,3.06),'top-5':(84.45,3.95)}; A7model={'top-1':3.06,'top-2':3.06,'top-5':3.95}
for k,c in H.items():
    f=lambda n:(round(100*sum(c)/3/n,2),round(s.pstdev([100*x/n for x in c]),2))
    print(k,'of 16',f(16),'of 15, same hits',f(15),'| A7 human row',A7[k],'| A7 model row SD',A7model[k])
print('If every person had solved the deleted molecule, top-1 of 15 would be',round(100*(30-3)/45,2))
