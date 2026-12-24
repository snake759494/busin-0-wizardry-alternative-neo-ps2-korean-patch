import glob
f=open(glob.glob('Busin*v2.01).iso')[0],'rb')
import os
os.makedirs('work/ex',exist_ok=True)
for l,n,o in[(16029,839661568,'PACKDATA.DIG'),(457143,4185776,'SLPM_653.78'),(459187,54,'SYSTEM.CNF')]:
    f.seek(l*2048);open('work/ex/'+o,'wb').write(f.read(n))
