# Hand Tracking - I LOVE YOU Gesture Recognition

Program Python untuk mendeteksi gesture tangan yang membentuk pesan **"I LOVE YOU"** dalam bahasa isyarat menggunakan MediaPipe dan OpenCV.

## 🎥 NEW! Versi Realtime dengan Webcam

Sekarang tersedia **versi realtime** yang membuka kamera langsung!

```bash
python hand_tracking_realtime.py
```

**Fitur Realtime:**
- ✅ Deteksi gesture secara realtime dari webcam
- ✅ Interactive UI dengan progress bar
- ✅ Auto-record gesture (hold 1 detik)
- ✅ Live landmark visualization (21 points)
- ✅ Screenshot support (tekan 'S')
- ✅ Clear message (tekan 'C')
- ✅ 30 FPS real-time processing

👉 **[Baca panduan lengkap: REALTIME_GUIDE.md](REALTIME_GUIDE.md)**

---

## Hasil Deteksi (Versi Image)

Berdasarkan analisis foto Anda:
- **Foto 1** (22_36_58): Open Hand (5 jari terbuka)
- **Foto 2** (22_37_07): **LOVE** gesture terdeteksi! ✓
- **Foto 3** (22_37_15): Unknown (3 jari, perlu penyesuaian gesture)

## Fitur

### 🎥 1. hand_tracking_realtime.py (*** TERBARU! REKOMENDASI! ***)
- Realtime detection dengan webcam
- Interactive UI dengan progress bar
- Auto-record gesture dengan hold 1 detik
- Live visualization 21 landmark points
- Controls: Q=Quit, C=Clear, S=Screenshot
- 30 FPS processing
- **[Panduan Lengkap: REALTIME_GUIDE.md](REALTIME_GUIDE.md)**

### 2. hand_tracking_mediapipe.py (Untuk File Foto)
- Menggunakan MediaPipe Hand Landmarker (21 landmark points)
- Akurasi tinggi dalam mendeteksi gesture
- Visualisasi lengkap dengan landmark tangan
- Output: `mediapipe_result_*.jpg`

### 3. hand_tracking_simple.py
- Metode alternatif dengan skin color detection
- Lebih ringan tetapi kurang akurat
- Output: `result_*.jpg`

## Instalasi

### Persyaratan
- Python 3.8+
- pip (Python package manager)

### Install Dependencies

```bash
pip install -r requirements.txt
```

Atau install manual:
```bash
pip install opencv-python mediapipe numpy
```

## Cara Penggunaan

### 🎥 Metode 1: Realtime dengan Webcam (REKOMENDASI)

```bash
python hand_tracking_realtime.py
```

Program akan:
1. Membuka webcam otomatis
2. Mendeteksi tangan dan gesture secara realtime
3. Menampilkan UI interaktif dengan panduan
4. Merekam gesture yang di-hold selama 1 detik
5. Menampilkan pesan yang terbentuk

**Kontrol:**
- **Q** atau **ESC**: Keluar
- **C**: Clear message
- **S**: Save screenshot

**Cara merekam gesture:**
1. Buat gesture yang diinginkan (I, LOVE, atau YOU)
2. Tahan gesture stabil selama 1 detik
3. Progress bar akan terisi penuh
4. Gesture akan terekam otomatis!

👉 **[Panduan lengkap realtime: REALTIME_GUIDE.md](REALTIME_GUIDE.md)**

---

### 📸 Metode 2: Dari File Foto (MediaPipe)

```bash
python hand_tracking_mediapipe.py
```

Program akan:
1. Download model MediaPipe otomatis (file hand_landmarker.task ~11MB)
2. Memproses semua gambar `WIN_*.jpg` di folder
3. Mendeteksi 21 landmark points pada tangan
4. Mengenali gesture berdasarkan posisi jari
5. Menyimpan hasil dengan nama `mediapipe_result_*.jpg`
6. Menampilkan ringkasan deteksi di console

### 📸 Metode 3: Simple Computer Vision

```bash
python hand_tracking_simple.py
```

Metode ini lebih cepat tetapi kurang akurat.

## Panduan Gesture "I LOVE YOU"

Untuk membentuk pesan "I LOVE YOU" lengkap, gunakan gesture berikut:

### Huruf "I"
- **1 jari**: Hanya kelingking yang terentang
- Semua jari lain dalam posisi tertutup (mengepal)

### Kata "LOVE" (ILY Sign)
- **3 jari**: Ibu jari + Telunjuk + Kelingking terentang
- Jari tengah dan jari manis tertutup
- Ini adalah simbol universal "I Love You" dalam bahasa isyarat

### Kata "YOU"
- **1 jari**: Hanya telunjuk yang terentang (pointing)
- Atau **2 jari**: Telunjuk + Jari tengah (peace sign sebagai alternatif)

## Struktur Output

Setiap gambar yang diproses akan menghasilkan:

### File Output MediaPipe
- `mediapipe_result_WIN_*.jpg` - Gambar dengan landmark tangan dan label gesture

### Informasi Console
```
[1/3] Memproses: WIN_20261124_22_36_58_Pro.jpg
----------------------------------------------------------------------
  Membaca gambar...
  Mendeteksi tangan...
  [OK] Ditemukan 1 tangan
  [OK] Gesture teridentifikasi: LOVE
  [OK] Jumlah jari terentang: 3
  [OK] Hasil disimpan: mediapipe_result_WIN_20261124_22_36_58_Pro.jpg
```

## Teknologi

- **OpenCV (cv2)** - Pemrosesan gambar dan visualisasi
- **MediaPipe** - Deteksi 21 landmark points pada tangan
- **NumPy** - Operasi numerik dan array
- **Python 3** - Bahasa pemrograman

## Cara Kerja MediaPipe

MediaPipe mendeteksi 21 landmark points pada tangan:
- 0: Wrist (pergelangan tangan)
- 1-4: Thumb (ibu jari)
- 5-8: Index finger (telunjuk)
- 9-12: Middle finger (jari tengah)
- 13-16: Ring finger (jari manis)
- 17-20: Pinky (kelingking)

Program menganalisis posisi relatif landmark untuk menentukan jari mana yang terentang.

## Troubleshooting

### Gesture tidak terdeteksi dengan benar
- Pastikan tangan terlihat jelas di kamera
- Latar belakang tidak terlalu ramai
- Cahaya cukup terang dan merata
- Gesture dibuat dengan jelas dan sempurna
- Tangan tidak terlalu dekat atau terlalu jauh dari kamera

### Model tidak ter-download
- Pastikan koneksi internet aktif
- File `hand_landmarker.task` (~11MB) akan diunduh otomatis
- Jika gagal, download manual dari: https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task

### Error encoding Windows
Program sudah disesuaikan untuk Windows console encoding (CP1252/UTF-8).

## Tips Foto Terbaik

1. **Pencahayaan**: Gunakan cahaya yang terang dan merata
2. **Background**: Latar belakang polos/kontras dengan warna kulit
3. **Jarak**: Tangan mengisi 40-60% frame
4. **Posisi**: Tangan tegak lurus menghadap kamera
5. **Fokus**: Pastikan tangan tidak blur

## File-file dalam Project

- `hand_tracking_mediapipe.py` - Program utama dengan MediaPipe
- `hand_tracking_simple.py` - Versi alternatif dengan CV sederhana
- `requirements.txt` - Daftar dependencies
- `hand_landmarker.task` - Model MediaPipe (auto-download)
- `WIN_*.jpg` - Foto input original
- `mediapipe_result_*.jpg` - Hasil deteksi MediaPipe
- `result_*.jpg` - Hasil deteksi simple CV

## Lisensi

Program ini dibuat untuk keperluan edukasi dan pembelajaran computer vision.

## Kontributor

Dibuat dengan ❤️ menggunakan MediaPipe dan OpenCV

---

**Selamat mencoba! Jika berhasil membentuk "I LOVE YOU", bagikan ke teman-teman Anda!** 🤟
