"""Menyiapkan foto untuk tulisan: python3 _situs/foto.py FOTO_ASLI nama-foto
Hasil: img/nama-foto.jpg dan .webp, lebar paling besar 1600 px, tanpa data lokasi."""
import sys,os,re
from PIL import Image,ImageOps
asal,nama=sys.argv[1:3]
if not re.fullmatch(r'[a-z0-9-]+',nama): sys.exit('Nama foto hanya boleh huruf kecil, angka, dan tanda -')
akar=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/img/'
if os.path.exists(akar+nama+'.jpg') and '--ganti' not in sys.argv: sys.exit('Nama sudah dipakai: '+nama)
i=ImageOps.exif_transpose(Image.open(asal)).convert('RGB'); w=i.width
if w<1000: print(f'PERIKSA: lebar foto hanya {w} px, bisa terlihat pecah di layar besar')
i.thumbnail((1600,2000),Image.LANCZOS); b=Image.new('RGB',i.size); b.paste(i)
b.save(akar+nama+'.jpg',quality=84,optimize=True,progressive=True); b.save(akar+nama+'.webp',quality=80,method=6)
print('img/'+nama+'.jpg',b.size,os.path.getsize(akar+nama+'.webp')//1024,'KB webp')
