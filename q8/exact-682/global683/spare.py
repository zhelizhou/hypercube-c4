from cleared import *
from four_links import rows as mixed,graphs,price
from collections import Counter
from functools import cache
# W measured in sixths. Position zero is x, b,t for incoming edge
def lowrows():
 for _,d,n,row in mixed():
  L=[i for i,(r,t,b) in enumerate(row) if r==3 and t==2 and b==3 and row[i-1][0]==3]
  if len(L)>1:continue
  # actual D in sixths
  raw=sum(price(r,t,row[(i+1)%4][1],row[i-1][0],row[(i+1)%4][0],b,row[(i+1)%4][2])+12*b//t for i,(r,t,b) in enumerate(row))+6*len(L)-24
  if L:
   i=L[0]
   ok=row[i-1][1]==row[(i+1)%4][1]==1
   # if other face deficit then both neighbours are t1
   if ok and raw>6:yield row,n,raw-12,(i,1)
   yield row,n,raw-6,(i,0)
  else:yield row,n,raw,None
if __name__=='__main__':
 cc=Counter()
 for row,n,p,v in lowrows():
  if p<=6:cc[n,p,v and v[-1]]+=1
 print(cc)
 for row,n,p,v in lowrows():
  if v and p<=6:print(row,n,p,v)
