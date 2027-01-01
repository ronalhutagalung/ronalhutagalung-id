"""Menambahkan artikel dan opini ke ronalhutagalung.id. Lihat PANDUAN.md.

python3 _situs/terbit.py                    perbarui situs dari semua naskah
python3 _situs/terbit.py --pratinjau DIR    lalu salin hasilnya ke DIR untuk draf

Program ini tidak membuat ulang halaman lain. Ia hanya menyisipkan tautan tulisan."""
import glob,os,re,html,datetime,json,sys,shutil,urllib.parse
AKAR=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; BASE='https://ronalhutagalung.id/'
def wa(topik):
    t=f"Halo Tim Ronal Hutagalung, saya ingin berdiskusi tentang {topik}.\n\nNama:\nInstansi:\nKota:\nJumlah peserta:\nPerkiraan tanggal:\nTantangan utama:"
    return "https://wa.me/6282110000650?text="+urllib.parse.quote(t)
BLN='Januari Februari Maret April Mei Juni Juli Agustus September Oktober November Desember'.split()
tgl=lambda d:f"{int(d[8:])} {BLN[int(d[5:7])-1]} {d[:4]}"
esc=lambda s:html.escape(s,quote=True)
WAJIB=('judul','jenis','tanggal','ringkasan','deskripsi')

def muat(folder):
    hasil=[]
    for f in sorted(glob.glob(folder+'*.md')):
        slug=os.path.basename(f)[:-3]; t=open(f,encoding='utf-8').read()
        m=re.match(r'---\n(.*?)\n---\n(.*)',t,re.S)
        if not m: raise SystemExit(f'{slug}: bagian atas naskah (---) tidak ditemukan')
        x={k.strip():v.strip() for k,v in (b.split(':',1) for b in m[1].split('\n') if b.strip())}
        salah=[k for k in WAJIB if not x.get(k)]
        if not re.fullmatch(r'[a-z0-9-]+',slug): salah.append('nama berkas hanya boleh huruf kecil, angka, dan tanda -')
        if x.get('jenis') not in ('Artikel','Opini'): salah.append('jenis harus Artikel atau Opini')
        try: datetime.date.fromisoformat(x.get('tanggal',''))
        except ValueError: salah.append('tanggal harus seperti 2027-01-31')
        if len(x.get('deskripsi',''))>165: salah.append(f"deskripsi {len(x['deskripsi'])} huruf, paling banyak 165")
        if x.get('foto') and not x.get('foto_alt'): salah.append('foto_alt')
        if re.search(r'\[(ISI|CEK)[^\]]*\]',t): salah.append('masih ada tanda [ISI] atau [CEK]')
        if re.search(r'!\[\s*\]\(',m[2]): salah.append('ada gambar tanpa teks alternatif')
        akar=AKAR
        for g in re.findall(r'\((img/[^ )]+)',m[2])+([x['foto']] if x.get('foto') else []):
            if not os.path.exists(os.path.join(akar,g)): salah.append('gambar tidak ada: '+g)
            elif g.endswith('.jpg') and not os.path.exists(os.path.join(akar,g[:-4]+'.webp')): salah.append('belum ada versi webp: '+g)
        if salah: raise SystemExit(f'{slug}: perbaiki dulu -> '+'; '.join(salah))
        if x['jenis']=='Artikel' and '## Rujukan' not in m[2]: print('PERIKSA',slug,': artikel belum punya bagian Rujukan')
        x.update(slug=slug,isi=m[2]); x.setdefault('diperbarui',x['tanggal']); hasil.append(x)
    return sorted(hasil,key=lambda x:(x['tanggal'],x['slug']),reverse=True)

def _gambar(src,alt,ket='',utama=False):
    uk=''
    try:
        from PIL import Image
        w,h=Image.open(AKAR+src).size; uk=f' width="{w}" height="{h}"'
    except Exception: pass
    src=re.sub(r'\.jpg$','.webp',src)
    return f'<figure><img src="{src}" alt="{alt}"{uk}'+('' if utama else ' loading="lazy"')+'>'+(f'<figcaption>{ket}</figcaption>' if ket else '')+'</figure>'

def _isi(md):
    import markdown
    h=markdown.markdown(md,extensions=['extra','sane_lists'],output_format='html')
    def g(m):
        a=dict(re.findall(r'(\w+)="([^"]*)"',m[1])); return _gambar(a['src'],a.get('alt',''),a.get('title',''))
    return re.sub(r'<p>\s*<img ([^>]*?)/?>\s*</p>',g,h)

def _baris(x): return f'<li><time datetime="{x["tanggal"]}">{tgl(x["tanggal"])}</time><div><h3><a href="{x["slug"]}">{esc(x["judul"])}</a></h3><p><span class="jenis">{x["jenis"]}.</span> {esc(x["ringkasan"])}</p></div></li>'

def nama_layanan(L):
    f=AKAR+L+'.html'
    if not os.path.exists(f): raise SystemExit('Halaman layanan tidak ada: '+L)
    return html.unescape(re.sub('<[^>]+>','',re.search(r'<h1[^>]*>(.*?)</h1>',open(f,encoding='utf-8').read(),re.S)[1]))

def halaman(x,semua):
    L=x.get('layanan',''); N=nama_layanan(L) if L else ''
    opini=x['jenis']=='Opini'
    foto=_gambar(x['foto'],esc(x['foto_alt']),esc(x.get('foto_ket','')),True) if x.get('foto') else ''
    catatan='<p class="kutip">Tulisan ini adalah pendapat pribadi Ronal Hutagalung.</p>' if opini else ''
    ubah=f', diperbarui {tgl(x["diperbarui"])}' if x['diperbarui']!=x['tanggal'] else ''
    lain=[y for y in semua if y is not x][:3]
    baca=f'<section class="catat"><div class="w isi"><h2>Tulisan lain</h2><ul class="brt">{"".join(map(_baris,lain))}</ul></div></section>' if lain else ''
    topik=x.get('ajakan_topik','pelatihan untuk tim kami')
    layan=f'<p><a href="{L}" style="color:#fff">Lihat {N[0].lower()+N[1:]}</a></p>' if L else ''
    body=f'''<section class="kepala"><div class="artikel"><h1>{esc(x['judul'])}</h1><p class="ringkas">{esc(x['ringkasan'])}</p><p class="ttl">{x['jenis']} oleh <a href="profil-ronal-hutagalung">Ronal Hutagalung</a>, {tgl(x['tanggal'])}{ubah}</p></div></section>
<section><article class="artikel">{foto}
{_isi(x['isi'])}
{catatan}</article></section>{baca}
<section class="tutup"><div class="w"><h2>{esc(x.get('ajakan','Ingin membahas ini dengan tim Anda?'))}</h2><p>{esc(x.get('ajakan_teks','Ceritakan jumlah peserta dan situasi yang sedang mereka hadapi.'))}</p><a class="btn" href="{wa(topik)}">Diskusikan lewat WhatsApp</a>{layan}</div></section>'''
    gb=(x.get('foto') or 'img/ronal-panggung.jpg')[4:]
    ld=[{"@type":"OpinionNewsArticle" if opini else "Article","headline":x['judul'],"description":x['deskripsi'],"inLanguage":"id","datePublished":x['tanggal'],"dateModified":x['diperbarui'],"author":{"@id":BASE+"#ronal"},"publisher":{"@id":BASE+"#ronal"},"mainEntityOfPage":BASE+x['slug'],"image":BASE+'img/'+gb}]
    t=shell(x['slug'],esc(x.get('judul_google',x['judul'])),esc(x['deskripsi']),esc(x['deskripsi']),body,ld,gb)
    return t.replace('og:type" content="website"','og:type" content="article"')

def daftar(T):
    body=f'<section class="kepala"><div class="w isi"><h1>Tulisan Ronal Hutagalung</h1><p class="ringkas">Artikel dan opini tentang komunikasi, kepemimpinan, dan pendidikan.</p></div></section><section><div class="w isi"><ul class="brt">{"".join(map(_baris,T))}</ul></div></section>'
    return shell('tulisan','Tulisan Ronal Hutagalung | Artikel dan Opini','Artikel dan opini Ronal Hutagalung tentang komunikasi, kepemimpinan, dan pendidikan.','Daftar artikel dan opini Ronal Hutagalung.',body,[{"@type":"Blog","url":BASE+"tulisan","name":"Tulisan Ronal Hutagalung","inLanguage":"id","author":{"@id":BASE+"#ronal"}}],'ronal-panggung.jpg')

def shell(slug,title,desc,search,body,ld,img):
    """Memakai kepala dan kaki halaman Klien yang sedang tayang, supaya selalu sama dengan situsnya."""
    t=open(AKAR+'klien-ronal-hutagalung.html',encoding='utf-8').read(); url=BASE+slug
    graf=json.loads(re.search(r'ld\+json">(.*?)</script>',t,re.S)[1])['@graph']
    graf=[g for g in graf if str(g.get('@id','')).endswith(('#ronal','#rhlc'))]
    J=json.dumps({"@context":"https://schema.org","@graph":graf+ld},ensure_ascii=False).replace('</','<\\/')
    def g(p,b):
        nonlocal t
        t,n=re.subn(p,lambda m:b,t,count=1,flags=re.S)
        if not n: raise SystemExit('Bentuk halaman Klien berubah, tidak ketemu: '+p)
    g(r'<title>.*?</title>',f'<title>{title}</title>'); g(r'<meta name="claude:search"[^>]*>',f'<meta name="claude:search" content="{search}">')
    g(r'<meta name="description"[^>]*>',f'<meta name="description" content="{desc}">'); g(r'<link rel="canonical"[^>]*>',f'<link rel="canonical" href="{url}">')
    for k,v in (('title',title),('description',desc),('url',url),('image',BASE+'img/'+img)): g(rf'<meta property="og:{k}"[^>]*>',f'<meta property="og:{k}" content="{v}">')
    g(r'<script type="application/ld\+json">.*?</script>',f'<script type="application/ld+json">{J}</script>')
    g(r'<main id="utama">.*?</main>',f'<main id="utama">{body}</main>')
    return t.replace(' aria-current=page','')

def kartu(T): return f'<section><div class="w isi"><h2>Tulisan terbaru</h2><ul class="brt">{"".join(map(_baris,T))}</ul><p><a href="tulisan">Lihat semua tulisan</a></p></div></section>'

def terkait(slug,T):
    c=[x for x in T if x.get('layanan')==slug][:3]
    return f'<section class="catat"><div class="w isi"><h2>Bacaan terkait</h2><ul class="brt">{"".join(map(_baris,c))}</ul></div></section>' if c else ''

A,Z='<!--tulisan:awal-->','<!--tulisan:akhir-->'
def sisip(f,T):
    """Mengubah menu, kaki halaman, dan blok bacaan. Bagian lain tidak disentuh."""
    nama=os.path.basename(f)[:-5]; asli=t=open(f,encoding='utf-8').read()
    if 'id="utama"' not in t: return
    t=re.sub(r'<a href="tulisan"[^>]*>Tulisan</a>(?=</nav>)','',t); t=t.replace('<li><a href="tulisan">Tulisan</a></li>','')
    t=re.sub(re.escape(A)+'.*?'+re.escape(Z),'',t,flags=re.S)
    if len(T)>=3: t=t.replace('</nav>','<a href="tulisan"'+(' aria-current=page' if nama=='tulisan' else '')+'>Tulisan</a></nav>')
    if T:
        b='<li><a href="kontak-booking">Kontak dan booking</a></li>'
        if b in t: t=t.replace(b,b+'<li><a href="tulisan">Tulisan</a></li>')
        else: print('PERIKSA',nama,': tempat tautan Tulisan di kaki halaman tidak ketemu')
    blok=(kartu(T[:3]) if len(T)>=3 else '') if nama=='index' else terkait(nama,T)
    if blok:
        if '<section class="tutup">' in t: t=t.replace('<section class="tutup">',A+blok+Z+'<section class="tutup">',1)
        else: print('PERIKSA',nama,': tempat bacaan terkait tidak ketemu')
    if t!=asli: open(f,'w',encoding='utf-8').write(t); print('disisipi',nama)

def peta(T):
    f=AKAR+'sitemap.xml'; t=open(f,encoding='utf-8').read()
    isi=[(x['slug'],x['diperbarui']) for x in T]+([('tulisan',max(x['diperbarui'] for x in T))] if T else [])
    for s,d in isi:
        t=re.sub(rf'<url><loc>{re.escape(BASE+s)}</loc>.*?</url>\n?','',t,flags=re.S)
        t=t.replace('</urlset>',f'<url><loc>{BASE}{s}</loc><lastmod>{d}</lastmod></url>\n</urlset>')
    open(f,'w',encoding='utf-8').write(t)

def pratinjau(D):
    """Salinan untuk draf: tautan antarhalaman diberi .html supaya bisa dibuka di luar situs."""
    os.makedirs(D,exist_ok=True); H={os.path.basename(f)[:-5] for f in glob.glob(AKAR+'*.html')}
    for f in glob.glob(AKAR+'*.html'):
        if f.endswith('404.html'): continue
        t=open(f,encoding='utf-8').read()
        t=re.sub(r'href="/?(#[^"]*)?"',lambda m:f'href="index.html{m[1] or ""}"' if not (m[0].startswith('href="#')) else m[0],t)
        t=re.sub(r'href="/?([a-z0-9-]+)(#[^"]*)?"',lambda m:f'href="{m[1]}.html{m[2] or ""}"' if m[1] in H else m[0],t)
        open(os.path.join(D,os.path.basename(f)),'w',encoding='utf-8').write(t)
    for x in ('gaya.css',): shutil.copy(AKAR+x,D)
    for x in ('img','font'): shutil.copytree(AKAR+x,os.path.join(D,x),dirs_exist_ok=True)
    shutil.copytree(AKAR+'_situs/tulisan',os.path.join(D,'naskah'),dirs_exist_ok=True,ignore=shutil.ignore_patterns('.*'))

if __name__=='__main__':
    T=muat(AKAR+'_situs/tulisan/')
    for x in T:
        f=AKAR+x['slug']+'.html'
        if os.path.exists(f) and '<article class="artikel">' not in open(f).read(): raise SystemExit('Alamat sudah dipakai halaman lain: '+x['slug'])
        open(f,'w',encoding='utf-8').write(halaman(x,T))
    if T: open(AKAR+'tulisan.html','w',encoding='utf-8').write(daftar(T))
    for f in sorted(glob.glob(AKAR+'*.html')): sisip(f,T)
    peta(T); print(len(T),'tulisan')
    if '--pratinjau' in sys.argv: pratinjau(sys.argv[sys.argv.index('--pratinjau')+1]); print('pratinjau siap')
