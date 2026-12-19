---
name: siluet-ayat
description: Bikin video islami 9:16 (Reels/Shorts) bergaya siluet sinematik — langit gradasi, siluet berlapis parallax, tokoh berpeci membawa pelita, teks Arab Amiri + terjemahan/caption Indonesia — dari audio tilawah ayat Al-Qur'an, dzikir, doa, atau potongan ceramah/kajian (file atau link IG/YouTube). Pakai saat user minta "video ayat", "video tilawah", "video dzikir", "video doa", "video ceramah/kajian", "gaya siluet", atau /siluet-ayat.
---

# Siluet Ayat (ayat, dzikir, doa, ceramah)

Semua digambar dengan kode di canvas (tanpa gambar AI), dirender lewat Chrome headless, lalu digabung dengan audio memakai ffmpeg.

## Persiapan (sekali saja)
- Folder kerja: `~/siluet-ayat`. Kalau belum ada, salin template skill ini: `cp -R <folder skill ini>/template ~/siluet-ayat && cd ~/siluet-ayat && npm install`.
- Butuh: Node.js 18+, ffmpeg/ffprobe, Google Chrome (atau set `CHROME_PATH`), dan `yt-dlp` untuk unduh dari link.
- **Watermark**: dibaca dari `~/siluet-ayat/config.json` (`{ "watermark": "@akunmu" }`). Kalau isinya masih `@akunmu`, tanyakan handle user sekali lalu simpan. Kosongkan (`""`) kalau user tidak mau watermark.
- Baca `~/siluet-ayat/README.md`. Acuan utama: `proyek/02-contoh-doa-pikiran-penuh/index.html` (sudah memuat semua aturan di bawah: tanpa hook, thumbnail, watermark, penyeimbang baris Arab, dan semua fungsi adegan `s1`…`s10`). `proyek/01-contoh-al-baqarah-155-157` menunjukkan pemakaian adegan badai → rumah roboh → pelita dinyalakan lagi (`s7`, `s8`), tapi masih versi lama (ada teks hook, belum ada thumbnail/watermark).

## Jenis konten
Alurnya sama, yang beda hanya isi teks dan header:
- **Ayat (tilawah)**: teks Arab Utsmani + terjemahan Kemenag. Header `QS. <SURAH> · <ayat>`.
- **Dzikir / doa**: teks Arab lengkap harakat dari sumber yang jelas (Al-Qur'an, hadits sahih, Hisnul Muslim) + terjemahan Indonesia. Header nama doa/dzikirnya, mis. `DOA KELUAR RUMAH`. Sebutkan sumbernya (mis. `HR. Abu Dawud`) di header kecil atau caption. Kalau user tidak menyebut lafadznya, tanyakan atau konfirmasi dulu; jangan mengarang lafadz atau perawi. **Doa bebas** (rangkaian doa tanpa sumber hadits) boleh dipakai kalau lafadznya diambil dari video referensi; jangan cantumkan "HR." di header maupun caption.
- **Ceramah / kajian**: biasanya tanpa teks Arab. Tampilkan kutipan ucapan penceramah sebagai teks utama (pakai slot `tr`, `ar` dikosongkan atau hanya diisi saat penceramah membaca ayat/hadits). Transkrip dari audio (Whisper kalau tersedia), lalu minta user cek ejaannya. Header nama penceramah atau tema. Potongan sekitar 30–60 detik, potong di akhir kalimat. Catatan teknis: kalau `ar: ''`, `textLayer` menghitung `yEnd = 156` sehingga terjemahan naik mepet header. Untuk segmen tanpa Arab, geser `yEnd` (mis. ~300) dan besarkan font kutipan (mis. `italic 54px Amiri`).

## Alur
1. **Audio**
   - Dari link, unduh dengan `yt-dlp` ke `audio/`. Durasi: cek dengan `ffprobe`.
   - Jangan menambah musik atau VO.
   - **Audio dari IG bisa mengandung efek suara** (nada "tuuut" naik, dentuman bass, nada datar). Cek spektrogram (`showspectrumpic`, linear 0–2000 Hz): garis lurus naik atau datar yang tidak ikut bergelombang seperti suara qari berarti efek. `tools/desweep.py` adalah contoh peredamnya (waktu dan frekuensinya harus disesuaikan), lalu minta user mendengarkan dulu.
2. **Teks dan timing**
   - Tentukan ayat/doa dan tulis teks Arab lengkap dengan harakat, plus terjemahan.
   - **Kalau sumbernya video yang sudah berteks**, baca teks Arab + terjemahannya langsung dari frame (crop area teks, `fps=2`, susun jadi montage) supaya lafadz sama persis dengan audio.
   - **Buang bagian CTA di akhir video sumber** (kartu "Komen …", "follow", dll.): potong audio di akhir suara (`-t <detik> -af afade=t=out`) dan simpan ke `audio/<nama>.m4a`.
   - Cari jeda dari energi audio (ffmpeg `silencedetect`, atau RMS per 0,1 dtk kalau ada backsound). Isi `SEGS` dengan detik yang tepat.
3. **Cerita visual**
   - Petakan makna tiap baris ke adegan. Pakai ulang fungsi adegan `s1`…`s10` atau buat yang baru dari bahan yang ada: `sky`, `ridge`, `palm`, `stiltHouse`, `man`, `lamp`, `rain`, `rays`, dll. Adegan memakai waktu absolut, jadi geser semua angka waktunya ke posisi barunya.
   - Satu adegan sekitar 3–8 detik. Ganti adegan di jeda. Warna mengikuti emosi teks, jangan monokrom.
   - **Aturan retensi (wajib):**
     - **Tanpa frame hitam di awal.** Pembukaan langsung frame terkuat dan terang (kilat, lentera menyala, warna hidup). Header, teks Arab, dan terjemahan baris pertama tampil penuh sejak awal. Fade hitam hanya di akhir.
     - **Tanpa teks hook di video.** `HOOK.b = 0`; `tr` pertama mulai di 0, dan `textLayer` menangani `q[0] === 0` tanpa fade-in.
     - **Thumbnail di 2 frame pertama.** Frame 0–1 (`t < 2/30`) berisi cover: adegan paling terang/emosional (`THUMB.scene` di waktu `THUMB.at`) + header kecil emas + hook besar 2 baris (`'baris1|baris2'`) + subjudul + watermark. Hook sesuai isi video, bukan klaim palsu. Hanya ~0,07 dtk sehingga tidak terlihat saat diputar, tapi bisa dipilih sebagai cover. Frame ke-3 langsung pembukaan biasa.
     - **Tidak ada visual statis lebih dari sekitar 4 detik.** Push-in pelan, kilat di pergantian arti, atau perubahan pose.
     - **Payoff akhir** (gelap → fajar) dipertahankan.
4. **Proyek**: `cp -R proyek/02-contoh-doa-pikiran-penuh proyek/<NN-nama>` (hapus mp4, `stills/`, dan `caption.txt` kalau ada). Ubah `DUR`, `SEGS`, judul header, `EDIT`, `THUMB`, dan adegannya.
   - **Penomoran**: folder proyek diberi nomor urut 2 digit lanjutan dari yang terakhir di `proyek/`, mis. `03-al-mulk-1-2`. Judul output juga diawali nomor yang sama.
5. **QC**
   - `node tools/render.mjs stills <nama> …` lalu lihat `stills/sheet.jpg`. Jumlah still ≤ 8 atau kelipatan 8.
   - Selalu sertakan still di 0 (thumbnail), 0.0667 (frame pertama video), 0.5, 1.5, 2.8, dan 3.5 detik.
   - Teks Arab 2 baris jangan menyisakan 1 kata sendirian di baris kedua (lihat penyeimbang `al` di `textLayer`).
   - Tokoh tidak terlalu kecil (tinggi ≥ 350), teks tidak menumpuk, latar depan tidak menutupi tokoh, tidak ada error di konsol.
6. **Final**
   - `./build.sh <nama> audio/<file> "<NN Judul>"`. Audio otomatis jadi AAC-LC 48 kHz.
   - Cek beberapa frame dari mp4 (termasuk frame 0–3), lalu ekspor cover: `ffmpeg -i "<video>.mp4" -frames:v 1 -q:v 2 "<NN> cover.jpg"`.
7. **Caption** (`proyek/<nama>/caption.txt`): baris pertama satu ajakan (mis. "Simpan doa ini…"), body singkat yang memuat frasa pencarian natural (mis. "doa saat gelisah"), baris kredit `Audio: @<pemilik>`, maksimal 5 hashtag. Tanpa link, tanpa "HR." untuk doa bebas.
8. **Laporan ke user**: singkat, dalam Bahasa Indonesia. Ingatkan kredit qari/penceramah/pemilik audio, dan cara memakai cover (IG: upload `cover.jpg` atau pilih frame paling awal; Shorts/TikTok: pilih frame paling awal).
