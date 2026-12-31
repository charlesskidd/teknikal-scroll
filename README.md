# Teknikal Scroll

Situs umpan kartu layar penuh berisi sinyal pasar IDX, US, Kripto, Forex, dan Global beserta panduan analisis teknikal bergambar dalam Bahasa Indonesia.

- Data pasar: [Analisis Teknikal](https://charlesskidd.github.io/analisis-teknikal/), bersumber dari Yahoo Finance. Setiap kartu sinyal menampilkan tanggal datanya.
- Panduan tambahan: [Ensiklopedia Pola Trading Lengkap](https://grokarsip.github.io/perpustakaan/pages/2835f961-ad34-46a3-8ecc-06e374ed4eef.html) dan [Playbook Konfluensi Multi-Aliran & Manajemen Risiko](https://grokarsip.github.io/perpustakaan/pages/5f04c088-ac16-4322-ab2c-5d7a73e30aed.html).
- Diagram panduan adalah ilustrasi edukatif. Seluruh materi untuk edukasi, bukan rekomendasi investasi.

## Membangun ulang data

Memerlukan Python 3 tanpa dependensi tambahan.

```bash
python3 build.py --source /path/ke/analisis-teknikal
python3 -m http.server 8000
```

Secara bawaan dibuat 20 kartu sinyal per pasar. Tambahkan `--per-market 30` atau `--all` untuk mengubah jumlahnya.

Situs statis ini diterbitkan melalui GitHub Pages dari cabang `main`.
