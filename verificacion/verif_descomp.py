# Comprobación independiente de la descomposición (datos INE EPA, tablas 82369 y 82335)
wN0,wN1,wF0,wF1 = 2174.8,2634.9,1639.6,2055.8
nN0,nN1,nF0,nF1 = 13575.9,14367.3,3057.7,4481.0
s0,s1 = nF0/(nN0+nF0), nF1/(nN1+nF1); sb=(s0+s1)/2
comp=(s1-s0)*((wF1-wN1)+(wF0-wN0))/2; within=sb*(wF1-wF0)+(1-sb)*(wN1-wN0)
print("ds pp", 100*(s1-s0), "comp", comp, "within", within, "suma", comp+within)
for b in [-0.026,-0.125,0.073]: print(b, (1-sb)*wN0*b*(s1-s0))
