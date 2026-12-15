import sys,subprocess
from PIL import Image
# usage: cmp.py <slug> <SefariaName> <scandir> page...  -> /tmp/cmp_<slug>_<page>.jpg  (scan left, build right)
slug,name,sd=sys.argv[1:4]; pages=sys.argv[4:]
import os,urllib.request
for p in pages:
    f=f'{sd}/{p}.jpg'
    if not os.path.exists(f) or os.path.getsize(f)<10000:
        subprocess.run(['curl','-sL','-m','90','-o',f,f'https://manuscripts.sefaria.org/vilna-romm/{name}_{p}.jpg'])
subprocess.run(['python3','-I','/home/claude/audit/shotm.py',slug,'800']+pages,check=True)
for p in pages:
    a=Image.open(f'{sd}/{p}.jpg').convert('RGB'); b=Image.open(f'/home/claude/audit/shots/{slug}_{p}_800.png').convert('RGB')
    h=1150; a=a.resize((int(a.width*h/a.height),h)); b=b.resize((int(b.width*h/b.height),h))
    c=Image.new('RGB',(a.width+b.width+10,h),'white'); c.paste(a,(0,0)); c.paste(b,(a.width+10,0)); c.save(f'/tmp/cmp_{slug}_{p}.jpg',quality=78)
print('ok')
