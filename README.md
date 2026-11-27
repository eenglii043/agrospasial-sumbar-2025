# PROJEK SAISN DATA 2026

Dashboard Python untuk penelitian **Analisis Pengaruh Curah Hujan dan Luas Panen terhadap Produktivitas Padi di Sumatera Barat Tahun 2025 Menggunakan Geographically Weighted Regression (GWR) dengan Pembobot Fixed Gaussian**.

## Tampilan utama
- Navigasi **tab horizontal** tanpa sidebar.
- Branding baru dengan judul besar **PROJEK SAISN DATA 2026**.
- Latar visual **Rumah Gadang**.
- Logo **ITERA** dan **Sains Data** di kanan atas.
- Tiga karakter pemandu dashboard: **Engli**, **Roma**, dan **Qois**.
- Penjelasan interaktif pada tiap fitur melalui tombol **Cara membaca** dan kartu pemandu.

## Cara menjalankan di VS Code
1. Ekstrak ZIP lalu buka folder `AgroSpasial_Python` di VS Code.
2. Buka terminal lalu jalankan:
   ```powershell
   py -3.12 -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe app.py
   ```
3. Buka `http://127.0.0.1:8000` di browser.

## Hot reload (opsional)
```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --reload
```

## Struktur penting
- `app.py` → backend FastAPI.
- `templates/index.html` → struktur dashboard.
- `public/assets/style.css` → styling dan animasi.
- `public/assets/dashboard.js` → logika interaktif tab, grafik, dan peta.
- `data/data_gabungan_gwr_2025.csv` → data sumber.
- `data/results.json` → hasil hitung ulang yang ditampilkan.
- `analysis/recalculate.py` → hitung ulang analisis.

## Deploy ke GitHub dan Vercel
```bash
git init
git add .
git commit -m "Initial PROJEK SAISN DATA 2026"
git branch -M main
git remote add origin https://github.com/USERNAME/NAMA-REPO.git
git push -u origin main
```
Lalu impor repository tersebut di Vercel.

## Catatan
- Dashboard ini tidak menggunakan istilah “lab” pada tampilan.
- Peta yang digunakan masih berbasis titik koordinat dari CSV, bukan shapefile poligon.
- Hasil model pada dashboard perlu Anda cocokkan kembali dengan output RStudio akhir sebelum publikasi ilmiah.
