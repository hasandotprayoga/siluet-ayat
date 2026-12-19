# Siluet Ayat

Skill [Claude Code](https://claude.com/claude-code) untuk membuat video islami vertikal 9:16 (Reels, Shorts, TikTok) bergaya **siluet sinematik**: langit bergradasi, siluet berlapis dengan parallax, tokoh berpeci yang membawa pelita, teks Arab (Amiri Quran) dan terjemahan Indonesia.

Cukup berikan audio tilawah, dzikir, doa, atau potongan ceramah (file atau link IG/YouTube). Claude menyusun teks dan timing, memilih adegan sesuai makna, merender video, membuat cover, dan menulis caption.

![Contoh frame](docs/preview.jpg)

Semua visual digambar dengan kode di canvas, tanpa gambar AI.

## Fitur
- Untuk **ayat Al-Qur'an, dzikir, doa, dan ceramah/kajian**.
- 10 adegan siap pakai (badai malam, teras gubuk, pasar tutup, makam, senja merah, awan terbuka, rumah roboh, pelita dinyalakan lagi, terasering keemasan, berjalan ke matahari terbit) dan bahan untuk membuat adegan baru.
- Aturan retensi bawaan: pembukaan terang tanpa fade hitam, tanpa teks hook yang menutupi, tidak ada visual diam lebih dari ~4 detik.
- **Thumbnail di 2 frame pertama** (bisa dipilih sebagai cover IG/Shorts) plus file `cover.jpg`.
- Watermark akun yang bisa diatur, penomoran proyek otomatis, dan caption siap tempel.

## Kebutuhan
- [Claude Code](https://claude.com/claude-code)
- Node.js 18+, ffmpeg (dengan ffprobe), Google Chrome
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) untuk mengunduh audio dari link

## Instalasi
```sh
git clone https://github.com/hasandotprayoga/siluet-ayat.git
cp -R siluet-ayat/skills/siluet-ayat ~/.claude/skills/
```

Lalu di Claude Code:
```
/siluet-ayat https://www.instagram.com/p/<id-post>/
```

Saat pertama dipakai, skill menyalin template ke `~/siluet-ayat`, menjalankan `npm install`, dan menanyakan handle watermark-mu (disimpan di `~/siluet-ayat/config.json`).

Chrome dicari di lokasi default macOS. Di Linux/Windows, set `CHROME_PATH` ke file Chrome-mu.

## Struktur
```
skills/siluet-ayat/
├── SKILL.md          instruksi untuk Claude
└── template/         disalin ke ~/siluet-ayat saat pertama dipakai
    ├── build.sh      render penuh + gabung audio
    ├── config.json   setelan watermark
    ├── tools/        render.mjs (Chrome headless), desweep.py (peredam efek suara)
    ├── fonts/        Amiri + Amiri Quran (OFL)
    └── proyek/       01 dan 02 sebagai contoh (index.html berisi adegan, teks, kamera)
```

Bisa juga dipakai tanpa Claude: lihat `skills/siluet-ayat/template/README.md`.

## Etika dan hak cipta
- Audio tilawah, doa, atau ceramah biasanya milik qari, penceramah, atau akun lain. Selalu cantumkan kredit pemilik audio saat mengunggah, dan minta izin kalau perlu.
- Pastikan teks Arab dan terjemahan benar. Untuk doa dan dzikir, sebutkan sumbernya; jangan menulis "HR." untuk doa yang tidak bersumber dari hadits.

## Lisensi
Kode: MIT. Font Amiri: SIL Open Font License 1.1.
