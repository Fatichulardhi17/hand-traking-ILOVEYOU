# -*- coding: utf-8 -*-
import cv2
import numpy as np
from pathlib import Path
import urllib.request
import os
import sys

# Set encoding untuk Windows console
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Import MediaPipe
try:
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
except ImportError as e:
    print(f"Error importing mediapipe: {e}")
    print("Silakan install mediapipe dengan: pip install mediapipe")
    exit(1)


class HandGestureRecognizer:
    def __init__(self):
        """Inisialisasi hand detector dengan MediaPipe"""
        print("Menginisialisasi MediaPipe Hand Landmarker...")
        self.model_path = self.download_model()
        
        # Setup hand landmarker options
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=2,
            min_hand_detection_confidence=0.3,
            min_hand_presence_confidence=0.3,
            min_tracking_confidence=0.3
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        print("[OK] MediaPipe Hand Landmarker siap!\n")
    
    def download_model(self):
        """Download model MediaPipe jika belum ada"""
        model_path = "hand_landmarker.task"
        if not os.path.exists(model_path):
            print("Mengunduh model hand landmarker...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            try:
                urllib.request.urlretrieve(url, model_path)
                print("[OK] Model berhasil diunduh!")
            except Exception as e:
                print(f"Error downloading model: {e}")
                exit(1)
        return model_path
    
    def draw_landmarks(self, image, hand_landmarks):
        """Gambar landmark tangan pada gambar"""
        height, width, _ = image.shape
        
        # Koneksi antar landmark
        connections = [
            # Thumb
            (0, 1), (1, 2), (2, 3), (3, 4),
            # Index finger
            (0, 5), (5, 6), (6, 7), (7, 8),
            # Middle finger
            (0, 9), (9, 10), (10, 11), (11, 12),
            # Ring finger
            (0, 13), (13, 14), (14, 15), (15, 16),
            # Pinky
            (0, 17), (17, 18), (18, 19), (19, 20),
            # Palm
            (5, 9), (9, 13), (13, 17)
        ]
        
        # Gambar koneksi
        for connection in connections:
            start_idx, end_idx = connection
            start_point = hand_landmarks[start_idx]
            end_point = hand_landmarks[end_idx]
            
            start_px = (int(start_point.x * width), int(start_point.y * height))
            end_px = (int(end_point.x * width), int(end_point.y * height))
            
            cv2.line(image, start_px, end_px, (0, 255, 0), 2)
        
        # Gambar landmark points
        for landmark in hand_landmarks:
            px = int(landmark.x * width)
            py = int(landmark.y * height)
            cv2.circle(image, (px, py), 5, (255, 0, 255), -1)
            cv2.circle(image, (px, py), 7, (255, 255, 255), 1)
        
        return image
    
    def is_finger_extended(self, landmarks, finger_tip_id, finger_pip_id):
        """Cek apakah jari terentang (tip lebih tinggi dari pip)"""
        tip = landmarks[finger_tip_id]
        pip = landmarks[finger_pip_id]
        return tip.y < pip.y
    
    def recognize_gesture(self, hand_landmarks):
        """Mengenali gesture tangan untuk I, LOVE, YOU"""
        if not hand_landmarks:
            return "Unknown", 0
        
        # ID landmark MediaPipe untuk jari
        WRIST = 0
        THUMB_CMC = 1
        THUMB_MCP = 2
        THUMB_IP = 3
        THUMB_TIP = 4
        INDEX_MCP = 5
        INDEX_PIP = 6
        INDEX_DIP = 7
        INDEX_TIP = 8
        MIDDLE_MCP = 9
        MIDDLE_PIP = 10
        MIDDLE_DIP = 11
        MIDDLE_TIP = 12
        RING_MCP = 13
        RING_PIP = 14
        RING_DIP = 15
        RING_TIP = 16
        PINKY_MCP = 17
        PINKY_PIP = 18
        PINKY_DIP = 19
        PINKY_TIP = 20
        
        # Cek jari mana yang terentang
        # Untuk ibu jari, cek posisi horizontal (berbeda dengan jari lainnya)
        wrist_x = hand_landmarks[WRIST].x
        thumb_tip_x = hand_landmarks[THUMB_TIP].x
        thumb_ip_x = hand_landmarks[THUMB_IP].x
        
        # Jika tangan kanan, ibu jari ke kiri; jika kiri, ibu jari ke kanan
        if thumb_tip_x < wrist_x:  # Tangan kanan
            thumb_extended = thumb_tip_x < thumb_ip_x
        else:  # Tangan kiri
            thumb_extended = thumb_tip_x > thumb_ip_x
        
        # Jari lainnya: cek vertikal
        index_extended = self.is_finger_extended(hand_landmarks, INDEX_TIP, INDEX_PIP)
        middle_extended = self.is_finger_extended(hand_landmarks, MIDDLE_TIP, MIDDLE_PIP)
        ring_extended = self.is_finger_extended(hand_landmarks, RING_TIP, RING_PIP)
        pinky_extended = self.is_finger_extended(hand_landmarks, PINKY_TIP, PINKY_PIP)
        
        # Hitung berapa jari yang terentang
        extended_count = sum([thumb_extended, index_extended, middle_extended, ring_extended, pinky_extended])
        
        # Debug info
        finger_status = {
            'thumb': thumb_extended,
            'index': index_extended,
            'middle': middle_extended,
            'ring': ring_extended,
            'pinky': pinky_extended,
            'total': extended_count
        }
        
        # Gesture "LOVE" (ILY sign) - ibu jari, telunjuk, dan kelingking terentang
        if thumb_extended and index_extended and pinky_extended and not middle_extended and not ring_extended:
            return "LOVE", extended_count
        
        # Gesture "I" - hanya kelingking terentang
        if pinky_extended and not index_extended and not middle_extended and not ring_extended and not thumb_extended:
            return "I", extended_count
        
        # Gesture "YOU" - telunjuk terentang (pointing)
        if index_extended and not middle_extended and not ring_extended and not pinky_extended:
            return "YOU", extended_count
        
        # Victory/Peace - telunjuk dan jari tengah
        if index_extended and middle_extended and not ring_extended and not pinky_extended and not thumb_extended:
            return "V (Peace)", extended_count
        
        # Semua jari terbuka (5 fingers)
        if extended_count == 5:
            return "Open Hand", extended_count
        
        # Tiga jari terentang - bisa jadi LOVE
        if extended_count == 3:
            if thumb_extended and index_extended and pinky_extended:
                return "LOVE", extended_count
            elif index_extended and middle_extended and ring_extended:
                return "Three Fingers", extended_count
            elif index_extended and middle_extended and pinky_extended:
                return "W Sign", extended_count
        
        return f"Unknown", extended_count
    
    def process_image(self, image_path):
        """Memproses gambar dan mendeteksi gesture"""
        print(f"  Membaca gambar...")
        
        # Baca gambar
        image = cv2.imread(str(image_path))
        if image is None:
            print(f"  [X] Gagal membaca gambar: {image_path}")
            return None, None, 0
        
        # Konversi BGR ke RGB untuk MediaPipe
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
        
        # Deteksi tangan
        print(f"  Mendeteksi tangan...")
        detection_result = self.detector.detect(mp_image)
        
        gesture = "No Hand Detected"
        finger_count = 0
        
        # Jika ada tangan terdeteksi
        if detection_result.hand_landmarks:
            print(f"  [OK] Ditemukan {len(detection_result.hand_landmarks)} tangan")
            
            # Gambar landmark pada gambar
            for hand_landmarks in detection_result.hand_landmarks:
                image = self.draw_landmarks(image, hand_landmarks)
            
            # Kenali gesture dari tangan pertama
            gesture, finger_count = self.recognize_gesture(detection_result.hand_landmarks[0])
            print(f"  [OK] Gesture teridentifikasi: {gesture}")
            print(f"  [OK] Jumlah jari terentang: {finger_count}")
        else:
            print(f"  [X] Tidak ada tangan terdeteksi")
        
        return image, gesture, finger_count
    
    def process_all_images(self, image_folder):
        """Memproses semua gambar di folder"""
        folder_path = Path(image_folder)
        image_files = sorted(list(folder_path.glob("WIN_*.jpg")))
        
        if not image_files:
            print("Tidak ada gambar ditemukan!")
            return
        
        results = []
        
        print("=" * 70)
        print("         MEDIAPIPE HAND GESTURE RECOGNITION - I LOVE YOU")
        print("=" * 70)
        print(f"\nDitemukan {len(image_files)} gambar untuk diproses\n")
        
        for idx, image_path in enumerate(image_files, 1):
            print(f"\n[{idx}/{len(image_files)}] Memproses: {image_path.name}")
            print("-" * 70)
            
            processed_image, gesture, finger_count = self.process_image(image_path)
            
            if processed_image is not None:
                # Tambahkan teks gesture ke gambar
                font = cv2.FONT_HERSHEY_DUPLEX
                text = f"Gesture: {gesture} ({finger_count} fingers)"
                
                # Ukuran gambar
                height, width = processed_image.shape[:2]
                
                # Tambahkan background untuk teks
                (text_width, text_height), baseline = cv2.getTextSize(text, font, 0.8, 2)
                
                # Background box
                cv2.rectangle(processed_image, 
                            (20, 20), 
                            (40 + text_width, 55 + text_height), 
                            (0, 0, 0), 
                            -1)
                
                # Border
                cv2.rectangle(processed_image, 
                            (20, 20), 
                            (40 + text_width, 55 + text_height), 
                            (0, 255, 0), 
                            2)
                
                # Teks
                cv2.putText(processed_image, text, (30, 45 + text_height), 
                           font, 0.8, (0, 255, 0), 2, cv2.LINE_AA)
                
                # Simpan hasil
                output_path = folder_path / f"mediapipe_result_{image_path.name}"
                cv2.imwrite(str(output_path), processed_image)
                
                results.append({
                    'file': image_path.name,
                    'gesture': gesture,
                    'fingers': finger_count,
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
            print(f"   > Fingers: {result['fingers']}")
            print(f"   > Output: {result['output']}")
            
            # Ekstrak kata kunci
            if "I" == result['gesture']:
                detected_letters.append("I")
            elif "LOVE" in result['gesture']:
                detected_letters.append("LOVE")
            elif "YOU" in result['gesture']:
                detected_letters.append("YOU")
            elif "Open Hand" in result['gesture']:
                detected_letters.append("OPEN")
            elif "V (" in result['gesture']:
                detected_letters.append("V")
            else:
                detected_letters.append("?")
        
        # Pesan final
        message = " ".join(detected_letters)
        print("\n" + "=" * 70)
        print(f"           PESAN YANG TERDETEKSI: {message}")
        print("=" * 70)
        
        if "I" in detected_letters and "LOVE" in detected_letters and "YOU" in detected_letters:
            print("\n" + "=" * 70)
            print("     SEMPURNA! Anda berhasil membentuk pesan 'I LOVE YOU'!")
            print("=" * 70)
        else:
            print("\nPANDUAN GESTURE:")
            print("   - 'I' -> 1 jari (hanya kelingking terentang)")
            print("   - 'LOVE' -> 3 jari (ibu jari + telunjuk + kelingking - ILY sign)")
            print("   - 'YOU' -> 1-2 jari (telunjuk pointing)")


def main():
    print("\n" + "=" * 70)
    print("     MEDIAPIPE HAND GESTURE RECOGNITION - I LOVE YOU")
    print("=" * 70)
    print("\nMemulai program...")
    print("Metode: MediaPipe Hand Landmarker (21 landmark points)\n")
    
    # Folder gambar
    image_folder = r"c:\Users\LENOVO\OneDrive\Documents\traking-hand"
    
    try:
        # Buat recognizer dan proses gambar
        recognizer = HandGestureRecognizer()
        recognizer.process_all_images(image_folder)
        
        print("\n" + "=" * 70)
        print("Program selesai! Silakan cek file mediapipe_result_*.jpg")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
