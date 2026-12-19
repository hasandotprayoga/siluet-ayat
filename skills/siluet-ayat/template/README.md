# Siluet Ayat

Template video islami 9:16 (tilawah ayat, dzikir, doa, atau potongan ceramah) bergaya **siluet sinematik**: langit bergradasi, siluet berlapis dengan parallax, tokoh berpeci yang membawa pelita, dan teks ayat (Amiri Quran) beserta terjemahannya. Semua digambar dengan kode di canvas, tanpa gambar AI.

## Struktur
- `proyek/<nama>/index.html`: satu video berisi adegan, waktu teks, dan kamera.
- `audio/`: audio tilawah, dzikir, doa, atau ceramah.
- `fonts/`: Amiri dan Amiri Quran (lisensi OFL).
- `tools/render.mjs`: perender (Chrome headless + playwright-core).
- `build.sh`: render penuh lalu gabungkan dengan audio.
- `config.json`: setelan watermark (`"watermark": "@akunmu"`, kosongkan kalau tidak perlu).

## Bikin video baru
1. Salin proyek contoh: `cp -R proyek/02-contoh-doa-pikiran-penuh proyek/<NN-nama-baru>`, lalu hapus mp4 dan stills di dalamnya.
2. Taruh audio di `audio/`. Unduh pakai `yt-dlp` kalau sumbernya dari IG atau YouTube.
3. Ubah `index.html` proyek baru:
   - `DUR`: durasi audio dalam detik.
   - `SEGS`: per ayat, berisi `a`/`b` (detik mulai/selesai teks Arab), `ar` (teks Arab), `tr` (`[mulai, selesai, terjemahan]`, boleh lebih dari satu).
   - Judul header di `textLayer`, mis. `'QS. AL-BAQARAH · 155–157'` atau `'DOA SAAT PIKIRAN PENUH'`.
   - `THUMB`: cover di 2 frame pertama (adegan, waktu adegan, hook `'baris1|baris2'`, subjudul).
   - `EDIT`: urutan adegan `[detik mulai, fungsi adegan, durasi crossfade]`.
   - Fungsi adegan `s1`…`s10` bisa dipakai ulang atau diubah: badai malam, teras gubuk, pasar tutup, makam kamboja, senja merah dan pohon mati, awan terbuka dan sinar, rumah roboh, pelita dinyalakan lagi lalu fajar, terasering keemasan berdoa, berjalan menuju matahari terbit.
4. Cek frame: `node tools/render.mjs stills <nama-baru> 1 5 10 20 30 40 50`, lalu lihat `proyek/<nama-baru>/stills/sheet.jpg`.
5. Render final: `./build.sh <nama-baru> audio/<file> "Judul Video"`. Render penuh memakan waktu sekitar 30–60 detik.

## Bahan yang bisa dipakai ulang (di index.html)
- Langit dan cahaya: `sky`, `glow`, `sunDisc`, `moonDisc`, `rays`, `clouds`, `fog`, `puff`.
- Alam dan bangunan: `ridge`/`ridgeY` (bukit berlapis), `palm`, `branch` (pohon), `grass`, `stiltHouse` (rumah panggung, bisa roboh lewat `cK`).
- Cuaca dan partikel: `rain`, `splashes`, `bolt`, `flashFill`, `motes`, `birds`, `smoke`.
- Tokoh: `man(x, y, tinggi, pose, {flip, rims})`.
  - Pose tersedia: `stand`, `bow`, `look`, `sit`, `kneel`, `reach`, `kneelUp`, `flinch`, `dua`, ditambah `walkPose(fase)`.
  - Campur dua pose dengan `lp(A, B, k)`.
- Pelita: `lamp(x, y, ukuran, nyala, t, {held, pool})`.
- Kamera: set `CAM = {x, y, z}` di setiap adegan. `layer(p, fn)` mengatur kedalaman parallax (0 = langit, 1 = latar depan).

## Catatan
- Audio selalu di-encode ulang ke AAC-LC 48 kHz. Kalau HE-AAC dari IG langsung di-copy, suaranya terdengar rusak di QuickTime.
- Cantumkan kredit qari, penceramah, atau pemilik audio saat mengunggah.
