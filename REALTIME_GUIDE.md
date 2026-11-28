# Hand Gesture Recognition - Realtime Guide

## 🎥 Versi Realtime dengan Webcam

Program ini membuka kamera secara langsung dan mendeteksi gesture tangan **"I LOVE YOU"** secara realtime!

## 🚀 Cara Menjalankan

```bash
python hand_tracking_realtime.py
```

Program akan:
1. ✅ Membuka webcam otomatis
2. ✅ Mendeteksi tangan secara realtime
3. ✅ Menampilkan 21 landmark points pada tangan
4. ✅ Mengenali gesture I, LOVE, YOU
5. ✅ Merekam gesture yang di-hold selama 1 detik
6. ✅ Menampilkan pesan yang terbentuk

## 🎮 Kontrol Keyboard

| Tombol | Fungsi |
|--------|--------|
| **Q** atau **ESC** | Keluar dari program |
| **C** | Clear message (hapus pesan) |
| **S** | Save screenshot (simpan tangkapan layar) |

## 📊 Tampilan Interface

### Panel Atas (Hijau)
- **Gesture**: Gesture yang terdeteksi saat ini
- **Fingers**: Jumlah jari yang terentang
- **FPS**: Frame per second (kecepatan deteksi)

### Panel Bawah (Biru)
- **Message**: Pesan yang sudah terekam (I LOVE YOU)
- **Progress Bar**: Menunjukkan progress hold gesture

### Panel Kanan (Kuning)
- **Gesture Guide**: Panduan gesture
  - I: Pinky only (hanya kelingking)
  - LOVE: Thumb + Index + Pinky (ILY sign)
  - YOU: Index pointing (telunjuk menunjuk)

## 🎯 Cara Merekam Gesture

### Step 1: Buat Gesture "I"
1. Kepalan tangan dengan **hanya kelingking** terentang
2. Tahan gesture selama **1 detik**
3. Progress bar akan terisi penuh
4. ✅ Gesture "I" terekam!

### Step 2: Buat Gesture "LOVE"
1. Bentangkan **ibu jari + telunjuk + kelingking**
2. Jari tengah dan jari manis tertutup
3. Tahan gesture selama **1 detik**
4. ✅ Gesture "LOVE" terekam!

### Step 3: Buat Gesture "YOU"
1. Hanya **telunjuk** yang terentang (pointing)
2. Semua jari lain tertutup
3. Tahan gesture selama **1 detik**
4. ✅ Gesture "YOU" terekam!

### Hasil
Message akan menampilkan: **I LOVE YOU** 🎉

## 🎨 Visualisasi Landmark

Program menampilkan 21 landmark points pada tangan:

**Warna Landmark:**
- 🔴 **Merah**: Fingertips (ujung jari)
- 🔵 **Biru**: Joint points (sendi-sendi)
- 🟢 **Hijau**: Connection lines (garis koneksi)

**21 Landmark Points:**
```
 0: Wrist (pergelangan)
 1-4: Thumb (ibu jari)
 5-8: Index finger (telunjuk)
 9-12: Middle finger (jari tengah)
13-16: Ring finger (jari manis)
17-20: Pinky (kelingking)
```

## ⚙️ Pengaturan Kamera

Program otomatis mencoba resolusi:
- **Width**: 1280 pixels
- **Height**: 720 pixels
- **FPS**: 30 frames per second

Jika webcam Anda tidak support, akan menggunakan resolusi default.

## 💡 Tips untuk Hasil Terbaik

### Pencahayaan
- ✅ Gunakan cahaya yang **terang dan merata**
- ✅ Hindari backlight (cahaya dari belakang)
- ❌ Jangan gunakan cahaya terlalu gelap

### Posisi Tangan
- ✅ Tangan **tegak menghadap kamera**
- ✅ Jarak **40-80 cm** dari kamera
- ✅ Tangan **di tengah frame**
- ❌ Jangan terlalu dekat/jauh

### Background
- ✅ Latar belakang **polos/kontras**
- ✅ Hindari background yang ramai
- ✅ Hindari objek yang bergerak di belakang

### Gesture
- ✅ Buat gesture dengan **jelas dan tegas**
- ✅ **Tahan stabil** selama 1 detik
- ✅ Semua jari **terlihat penuh**
- ❌ Jangan gerakan tangan saat hold

## 🔧 Troubleshooting

### Kamera tidak terbuka
```
[ERROR] Tidak dapat membuka kamera!
```

**Solusi:**
1. Pastikan webcam terhubung dengan baik
2. Tutup aplikasi lain yang menggunakan kamera (Zoom, Teams, dll)
3. Restart program
4. Coba webcam eksternal jika built-in tidak bekerja

### Gesture tidak terdeteksi
**Penyebab:**
- Pencahayaan kurang
- Tangan tidak terlihat penuh
- Gesture tidak jelas

**Solusi:**
- Tambah pencahayaan
- Posisikan tangan di tengah frame
- Buat gesture lebih jelas dan tegas

### FPS rendah (< 20)
**Penyebab:**
- Komputer kurang powerful
- Resolusi kamera terlalu tinggi

**Solusi:**
- Tutup aplikasi lain
- Kurangi resolusi di code (edit line 345-346)

### Gesture terekam double
**Penyebab:**
- Gesture yang sama di-hold terlalu lama

**Solusi:**
- Lepas gesture setelah terekam
- Tekan 'C' untuk clear message jika salah

## 📸 Menyimpan Screenshot

Tekan **'S'** untuk menyimpan tangkapan layar.

File akan disimpan dengan nama:
```
screenshot_YYYYMMDD_HHMMSS.jpg
```

Contoh:
```
screenshot_20261124_223000.jpg
```

Screenshot termasuk:
- ✅ Landmark tangan
- ✅ UI panels
- ✅ Message yang terekam
- ✅ Gesture guide

## 🎓 Teknis Detail

### Processing Flow
```
1. Capture frame dari webcam
2. Flip horizontal (mirror effect)
3. Convert BGR → RGB untuk MediaPipe
4. Detect hand dengan MediaPipe
5. Extract 21 landmark points
6. Analyze finger positions
7. Recognize gesture
8. Track gesture hold time
9. Record gesture jika hold ≥ 1 detik
10. Draw UI dan landmarks
11. Display frame
```

### Gesture Recognition Logic

**Thumb Extended Check:**
```python
if thumb_tip_x < wrist_x:  # Right hand
    thumb_extended = thumb_tip_x < thumb_ip_x
else:  # Left hand
    thumb_extended = thumb_tip_x > thumb_ip_x
```

**Other Fingers Check:**
```python
finger_extended = tip.y < pip.y  # Vertical check
```

**Gesture Pattern Matching:**
- **I**: Pinky=True, Others=False
- **LOVE**: Thumb=True, Index=True, Pinky=True, Middle=False, Ring=False
- **YOU**: Index=True, Others=False

## 🎯 Target Pesan

```
I LOVE YOU
```

Ketika ketiga gesture berhasil terekam, program akan menampilkan:
```
=======================================
PERFECT! You successfully spelled 'I LOVE YOU'!
=======================================
```

## 🔄 Reset dan Ulang

Untuk mulai dari awal:
1. Tekan **'C'** untuk clear message
2. Ulangi gesture dari "I"

## 📱 Kompatibilitas

**Operating System:**
- ✅ Windows 10/11
- ✅ Linux
- ✅ macOS

**Python Version:**
- ✅ Python 3.8+
- ✅ Python 3.9
- ✅ Python 3.10
- ✅ Python 3.11
- ✅ Python 3.12

**Camera:**
- ✅ Built-in webcam
- ✅ USB external webcam
- ✅ HD webcam (720p/1080p)

## 🆚 Perbedaan dengan Versi Image

| Fitur | Image Version | Realtime Version |
|-------|---------------|------------------|
| Input | File foto (.jpg) | Webcam live |
| Processing | Batch (semua foto) | Per frame |
| Speed | Slower (high quality) | Faster (30 FPS) |
| Interaction | None | Interactive |
| Recording | Manual | Auto (hold gesture) |
| UI | Simple label | Full interactive UI |
| Output | Image files | Live display |

## 📦 Dependencies

```
opencv-python==4.8+
mediapipe==1.2+
numpy==1.24+
```

Install:
```bash
pip install opencv-python mediapipe numpy
```

## 🎁 Extra Features

### Auto Mirror
Kamera di-mirror otomatis (seperti selfie) untuk kemudahan penggunaan.

### Progress Bar
Visual feedback untuk gesture hold time.

### Color Coding
- 🟢 Hijau = Gesture valid (I, LOVE, YOU)
- ⚪ Putih = Gesture lain
- 🔴 Merah = Fingertips
- 🔵 Biru = Joints

### FPS Counter
Monitoring performa realtime.

## 📚 Resources

- **MediaPipe Documentation**: https://mediapipe.dev/
- **OpenCV Documentation**: https://docs.opencv.org/
- **Hand Landmark Model**: 21-point hand landmark detection

## 🤝 Tips Berbagi

Ketika berhasil membentuk "I LOVE YOU":
1. Tekan **'S'** untuk screenshot
2. Share ke social media
3. Tag teman untuk mencoba
4. Challenge membuat gesture lain!

## 🏆 Challenge Mode

Coba buat pesan lebih panjang:
- **I LOVE YOU** (basic)
- **PEACE** (dengan peace sign)
- **HELLO** (dengan open hand)
- **BYE** (dengan wave gesture)

---

**Have fun with realtime hand gesture recognition!** 🤟❤️

Tekan **'Q'** untuk keluar kapan saja.
