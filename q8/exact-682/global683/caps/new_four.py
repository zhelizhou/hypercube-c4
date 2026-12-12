"""Degree-four counts after excluding c = 3."""
from four import *
if __name__=='__main__':
 assert prove(sys.argv[1],'idleOne',4,270000000,pairs4)<6540000000
 assert prove(sys.argv[1],'idleTop',4,660000000,pairs4)<7640000000
