"""Bounds on the count of degree-four vertices conditional on the degree interval."""
from tilt import *
pairs4={(a,b)for a in range(1,9)for b in range(1,9)if min(a,b)<4 or max(a,b)>6}
if __name__=='__main__':
 assert prove(sys.argv[1],'idleTiny',4,270000000,pairs4)<6810000000
 assert prove(sys.argv[1],'idleMid',4,480000000,pairs4)<7600000000
 assert prove(sys.argv[1],'idleHigh',4,640000000,pairs4)<8200000000
