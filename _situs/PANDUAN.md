# Panduan situs ronalhutagalung.id

Situs statis. GitHub Pages menayangkan cabang `main` dari folder utama. **Apa pun yang masuk ke `main` langsung tayang dan repositori ini terbuka untuk umum**, jadi draf tidak boleh di-commit.

## Berkas
- `_situs/tulisan/nama-alamat.md`: satu naskah per tulisan. Nama berkas menjadi alamatnya: `ronalhutagalung.id/nama-alamat`.
- `_situs/terbit.py`: mengubah naskah menjadi halaman, memperbarui `tulisan.html` dan `sitemap.xml`, serta menyisipkan tautan tulisan di halaman lain.
- `_situs/foto.py`: menyiapkan foto.

Halaman lain (beranda, profil, layanan, klien, kontak) disunting langsung di berkas HTML-nya. `terbit.py` hanya mengganti blok di antara `<!--tulisan:awal-->` dan `<!--tulisan:akhir-->`, tautan Tulisan di menu, dan tautan Tulisan di kaki halaman. Halaman tulisan sendiri jangan disunting langsung, karena dibuat dari naskah.

Butuh Python dengan `markdown` dan `pillow` (`pip install --break-system-packages markdown pillow`).

## Bagian atas naskah
```
---
judul: Judul tulisan
jenis: Artikel
tanggal: 2027-01-31
ringkasan: Satu atau dua kalimat yang langsung menjawab. Tampil di bawah judul.
deskripsi: Untuk Google, paling banyak 165 huruf.
foto: img/nama-foto-1.jpg
foto_alt: Apa yang terlihat di foto
foto_ket: Keterangan foto, tempat, tahun
layanan: leadership-training-gorontalo
ajakan: Judul ajakan di akhir halaman
ajakan_teks: Satu kalimat
ajakan_topik: pelatihan untuk supervisor baru
---
```
Wajib: judul, jenis (`Artikel` atau `Opini`), tanggal, ringkasan, deskripsi. Yang lain boleh dihapus. `foto_alt` wajib bila ada foto. Pilihan `layanan`: `trainer-public-speaking-gorontalo`, `leadership-training-gorontalo`, `corporate-training-gorontalo`, `konsultan-pengembangan-sekolah`. Untuk revisi setelah tayang, tambahkan `diperbarui: 2027-02-10`. `judul_google` boleh dipakai bila judul terlalu panjang.

## Isi naskah
Markdown biasa. Mulai subjudul dari `##`.
- Foto di tengah tulisan, di baris sendiri: `![Apa yang terlihat](img/nama-foto-2.jpg "Keterangan")`
- Kalimat yang ditonjolkan: `> kalimat`
- Langkah bernomor besar: `<ol class="langkah"><li><h3>Langkah</h3><p>Isi. <q>Contoh ucapan</q></p></li></ol>`
- Pasangan kalimat: `<ul class="ganti"><li><div><span>Hindari</span>“…”</div><div><span>Coba</span>“…”</div></li></ul>`
- Artikel ditutup `## Rujukan`. Opini otomatis diberi keterangan pendapat pribadi.

Tandai yang belum pasti dengan `[CEK: ...]` atau `[ISI: ...]`. Selama tanda itu ada, halaman tidak bisa dibuat.

## Foto
`python3 _situs/foto.py FOTO_ASLI nama-foto` membuat `img/nama-foto.jpg` dan `.webp` serta membuang data lokasi.

## Membuat dan menayangkan
```
git pull --ff-only origin main                        # selalu, karena situs bisa diubah dari tempat lain
python3 _situs/terbit.py --pratinjau /home/claude/pratinjau   # buat halaman dan salinan untuk draf
git status --short                                    # pastikan hanya berkas yang dimaksud yang berubah
git add -A && git commit -m "Tulisan: judul" && git push origin main
```
Halaman tayang sekitar 1–3 menit kemudian. Untuk menghapus tulisan, hapus naskah, halaman HTML, foto, dan barisnya di `sitemap.xml`, lalu jalankan `terbit.py` lagi.

Halaman `tulisan` muncul sejak tulisan pertama. Menu atas dan bagian "Tulisan terbaru" di beranda muncul otomatis setelah ada tiga tulisan.
