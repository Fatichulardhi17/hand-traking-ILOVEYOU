import cv2
import numpy as np
from pathlib import Path

class SimpleHandGestureRecognizer:
    """
    Recognizer sederhana untuk gesture I LOVE YOU
    Menggunakan deteksi kontur dan analisis jari
    """
    
    def __init__(self):
        pass
    
    def detect_hand_contour(self, image):
        """Deteksi kontur tangan menggunakan skin color detection"""
        # Konversi ke HSV
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Range warna kulit (HSV)
        lower_skin = np.array([0, 20, 70], dtype=np.uint8)
        upper_skin = np.array([20, 255, 255], dtype=np.uint8)
        
        # Buat mask untuk warna kulit
        mask = cv2.inRange(hsv, lower_skin, upper_skin)
        
        # Noise reduction
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.dilate(mask, kernel, iterations=4)
        mask = cv2.GaussianBlur(mask, (5, 5), 100)
        
        # Cari kontur
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        return contours, mask
    
    def count_fingers(self, contour, drawing):
        """Hitung jumlah jari yang terangkat menggunakan convexity defects"""
        try:
            # Dapatkan convex hull
            hull = cv2.convexHull(contour, returnPoints=False)
            
            if len(hull) > 3:
                # Dapatkan convexity defects
                defects = cv2.convexityDefects(contour, hull)
                
                if defects is not None:
                    finger_count = 0
                    
                    for i in range(defects.shape[0]):
                        s, e, f, d = defects[i, 0]
                        start = tuple(contour[s][0])
                        end = tuple(contour[e][0])
                        far = tuple(contour[f][0])
                        
                        # Hitung panjang sisi segitiga
                        a = np.sqrt((end[0] - start[0])**2 + (end[1] - start[1])**2)
                        b = np.sqrt((far[0] - start[0])**2 + (far[1] - start[1])**2)
                        c = np.sqrt((end[0] - far[0])**2 + (end[1] - far[1])**2)
                        
                        # Hitung sudut menggunakan cosine rule
                        angle = np.arccos((b**2 + c**2 - a**2) / (2 * b * c))
                        
                        # Jika sudut < 90 derajat, hitung sebagai jari
                        if angle <= np.pi / 2:
                            finger_count += 1
                            cv2.circle(drawing, far, 8, [255, 0, 0], -1)
                    
                    return finger_count + 1  # +1 karena jari pertama tidak terdeteksi oleh defect
            
            return 0
        except:
            return 0
    
    def recognize_gesture_by_fingers(self, finger_count):
        """Kenali gesture berdasarkan jumlah jari"""
        if finger_count == 1:
            return "I (1 finger)"
        elif finger_count == 2:
            return "YOU (2 fingers)" 
        elif finger_count == 3:
            return "LOVE (3 fingers - ILY)"
        elif finger_count == 5:
            return "Open Hand (5 fingers)"
        else:
            return f"Unknown ({finger_count} fingers)"
    
    def process_image(self, image_path):
        """Proses gambar dan deteksi gesture"""
        print(f"  Membaca gambar...")
        
        # Baca gambar
        image = cv2.imread(str(image_path))
        if image is None:
            print(f"  [X] Gagal membaca gambar: {image_path}")
            return None, None
        
        # Buat copy untuk drawing
        drawing = image.copy()
        
        # Deteksi kontur tangan
        print(f"  Mendeteksi tangan...")
        contours, mask = self.detect_hand_contour(image)
        
        gesture = "No Hand Detected"
        finger_count = 0
        
        if contours:
            # Ambil kontur terbesar (assumed sebagai tangan)
            max_contour = max(contours, key=cv2.contourArea)
            
            # Filter kontur yang terlalu kecil
            if cv2.contourArea(max_contour) > 5000:
                # Gambar kontur
                cv2.drawContours(drawing, [max_contour], -1, (0, 255, 0), 2)
                
                # Hitung jari
                finger_count = self.count_fingers(max_contour, drawing)
                
                # Kenali gesture
                gesture = self.recognize_gesture_by_fingers(finger_count)
                
                print(f"  [OK] Tangan terdeteksi")
                print(f"  [OK] Jumlah jari: {finger_count}")
                print(f"  [OK] Gesture: {gesture}")
            else:
                print(f"  [X] Kontur terlalu kecil, bukan tangan")
                gesture = "No significant hand detected"
        else:
            print(f"  [X] Tidak ada tangan terdeteksi")
        
        return drawing, gesture
    
    def process_all_images(self, image_folder):
        """Proses semua gambar dalam folder"""
        folder_path = Path(image_folder)
        image_files = sorted(list(folder_path.glob("WIN_*.jpg")))
        
        if not image_files:
            print("Tidak ada gambar ditemukan!")
            return
        
        results = []
        
        print("=" * 70)
        print("         SIMPLE HAND GESTURE RECOGNITION - I LOVE YOU")
        print("=" * 70)
        print(f"\nDitemukan {len(image_files)} gambar untuk diproses\n")
        
        for idx, image_path in enumerate(image_files, 1):
            print(f"\n[{idx}/{len(image_files)}] Memproses: {image_path.name}")
            print("-" * 70)
            
            processed_image, gesture = self.process_image(image_path)
            
            if processed_image is not None:
                # Tambahkan teks gesture ke gambar
                font = cv2.FONT_HERSHEY_DUPLEX
                text = f"Gesture: {gesture}"
                
                # Background untuk teks
                (text_width, text_height), baseline = cv2.getTextSize(text, font, 1, 2)
                
                cv2.rectangle(processed_image, 
                            (20, 20), 
                            (40 + text_width, 60 + text_height), 
                            (0, 0, 0), 
                            -1)
                
                cv2.rectangle(processed_image, 
                            (20, 20), 
                            (40 + text_width, 60 + text_height), 
                            (0, 255, 0), 
                            2)
                
                cv2.putText(processed_image, text, (30, 50 + text_height), 
                           font, 1, (0, 255, 0), 2, cv2.LINE_AA)
                
                # Simpan hasil
                output_path = folder_path / f"result_{image_path.name}"
                cv2.imwrite(str(output_path), processed_image)
                
                results.append({
                    'file': image_path.name,
                    'gesture': gesture,
                    'output': output_path.name
                })
                
                print(f"  [OK] Hasil disimpan: {output_path.name}")
        
        # Ringkasan
        print("\n" + "=" * 70)
        print("                     RINGKASAN HASIL")
        print("=" * 70)
        
        detected_letters = []
        for idx, result in enumerate(results, 1):
            print(f"\n{idx}. {result['file']}")
            print(f"   > Gesture: {result['gesture']}")
            print(f"   > Output: {result['output']}")
            
            # Ekstrak kata kunci
            if "I (" in result['gesture'] or "(1 finger" in result['gesture']:
                detected_letters.append("I")
            elif "LOVE" in result['gesture'] or "(3 finger" in result['gesture']:
                detected_letters.append("LOVE")
            elif "YOU" in result['gesture'] or "(2 finger" in result['gesture']:
                detected_letters.append("YOU")
            else:
                detected_letters.append("?")
        
        # Pesan final
        message = " ".join(detected_letters)
        print("\n" + "=" * 70)
        print(f"           PESAN YANG TERDETEKSI: {message}")
        print("=" * 70)
        
        if "I" in detected_letters and "LOVE" in detected_letters and "YOU" in detected_letters:
            print("\n" + "=" * 70)
            print("     Sempurna! Anda berhasil membentuk pesan 'I LOVE YOU'!")
            print("=" * 70)
        else:
            print("\nPANDUAN GESTURE:")
            print("   - 'I' -> 1 jari (kelingking)")
            print("   - 'LOVE' -> 3 jari (ibu jari, telunjuk, kelingking - ILY sign)")
            print("   - 'YOU' -> 2 jari (telunjuk dan jari tengah - pointing)")


def main():
    print("\n" + "=" * 70)
    print("     SIMPLE HAND GESTURE RECOGNITION - I LOVE YOU")
    print("=" * 70)
    print("\nMemulai program...")
    print("Metode: Computer Vision dengan deteksi kontur dan skin color\n")
    
    # Folder gambar
    image_folder = r"c:\Users\LENOVO\OneDrive\Documents\traking-hand"
    
    try:
        # Buat recognizer dan proses gambar
        recognizer = SimpleHandGestureRecognizer()
        recognizer.process_all_images(image_folder)
        
        print("\n" + "=" * 70)
        print("Program selesai! Silakan cek file result_*.jpg")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
