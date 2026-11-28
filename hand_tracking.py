import cv2
import numpy as np
from pathlib import Path
import urllib.request
import os

# Import MediaPipe
try:
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    from mediapipe import solutions
    from mediapipe.framework.formats import landmark_pb2
except ImportError as e:
    print(f"Error importing mediapipe: {e}")
    print("Silakan install mediapipe dengan: pip install mediapipe")
    exit(1)


class HandGestureRecognizer:
    def __init__(self):
        """Inisialisasi hand detector"""
        self.model_path = self.download_model()
        
        # Setup hand landmarker
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
    
    def download_model(self):
        """Download model MediaPipe jika belum ada"""
        model_path = "hand_landmarker.task"
        if not os.path.exists(model_path):
            print("Mengunduh model hand landmarker...")
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            try:
                urllib.request.urlretrieve(url, model_path)
                print("✓ Model berhasil diunduh!")
            except Exception as e:
                print(f"Error downloading model: {e}")
                exit(1)
        return model_path
    
    def draw_landmarks_on_image(self, rgb_image, detection_result):
        """Gambar landmark tangan pada gambar"""
        hand_landmarks_list = detection_result.hand_landmarks
        annotated_image = np.copy(rgb_image)
        
        # Loop through the detected hands
        for idx in range(len(hand_landmarks_list)):
            hand_landmarks = hand_landmarks_list[idx]
            
            # Draw the hand landmarks
            hand_landmarks_proto = landmark_pb2.NormalizedLandmarkList()
            hand_landmarks_proto.landmark.extend([
                landmark_pb2.NormalizedLandmark(x=landmark.x, y=landmark.y, z=landmark.z) 
                for landmark in hand_landmarks
            ])
            
            solutions.drawing_utils.draw_landmarks(
                annotated_image,
                hand_landmarks_proto,
                solutions.hands.HAND_CONNECTIONS,
                solutions.drawing_styles.get_default_hand_landmarks_style(),
                solutions.drawing_styles.get_default_hand_connections_style()
            )
        
        return annotated_image
    
    def is_finger_extended(self, landmarks, finger_tip_id, finger_pip_id):
        """Cek apakah jari terentang (tip lebih tinggi dari pip)"""
        tip = landmarks[finger_tip_id]
        pip = landmarks[finger_pip_id]
        return tip.y < pip.y
    
    def recognize_gesture(self, hand_landmarks):
        """Mengenali gesture tangan untuk I, LOVE, YOU"""
        if not hand_landmarks:
            return "Unknown"
        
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
        thumb_extended = hand_landmarks[THUMB_TIP].x < hand_landmarks[THUMB_IP].x if hand_landmarks[THUMB_TIP].x < hand_landmarks[WRIST].x else hand_landmarks[THUMB_TIP].x > hand_landmarks[THUMB_IP].x
        index_extended = self.is_finger_extended(hand_landmarks, INDEX_TIP, INDEX_PIP)
        middle_extended = self.is_finger_extended(hand_landmarks, MIDDLE_TIP, MIDDLE_PIP)
        ring_extended = self.is_finger_extended(hand_landmarks, RING_TIP, RING_PIP)
        pinky_extended = self.is_finger_extended(hand_landmarks, PINKY_TIP, PINKY_PIP)
        
        # Hitung berapa jari yang terentang
        extended_count = sum([thumb_extended, index_extended, middle_extended, ring_extended, pinky_extended])
        
        # Gesture "LOVE" (ILY sign) - ibu jari, telunjuk, dan kelingking terentang
        if thumb_extended and index_extended and pinky_extended and not middle_extended and not ring_extended:
            return "LOVE"
        
        # Gesture "I" - hanya kelingking terentang
        if pinky_extended and not index_extended and not middle_extended and not ring_extended and not thumb_extended:
            return "I"
        
        # Gesture "YOU" - telunjuk terentang (pointing)
        if index_extended and not middle_extended and not ring_extended and not pinky_extended:
            return "YOU"
        
        # Victory/Peace - telunjuk dan jari tengah
        if index_extended and middle_extended and not ring_extended and not pinky_extended:
            return "V (Peace)"
        
        # Semua jari terbuka (5 fingers)
        if extended_count == 5:
            return "Open Hand (5)"
        
        # Tiga jari (bisa jadi L, O, V, E lainnya)
        if extended_count == 3:
            if thumb_extended and index_extended and pinky_extended:
                return "LOVE"
            elif index_extended and middle_extended and ring_extended:
                return "Three Fingers"
        
        return f"Unknown ({extended_count} fingers)"
    
    def process_image(self, image_path):
        """Memproses gambar dan mendeteksi gesture"""
        print(f"  Membaca gambar...")
        
        # Baca gambar
        image = cv2.imread(str(image_path))
        if image is None:
            print(f"  ✗ Gagal membaca gambar: {image_path}")
            return None, None
        
        # Konversi BGR ke RGB untuk MediaPipe
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)
        
        # Deteksi tangan
        print(f"  Mendeteksi tangan...")
        detection_result = self.detector.detect(mp_image)
        
        gesture = "No Hand Detected"
        
        # Jika ada tangan terdeteksi
        if detection_result.hand_landmarks:
            print(f"  ✓ Ditemukan {len(detection_result.hand_landmarks)} tangan")
            
            # Gambar landmark pada gambar
            annotated_image = self.draw_landmarks_on_image(image_rgb, detection_result)
            
            # Konversi kembali ke BGR untuk OpenCV
            image = cv2.cvtColor(annotated_image, cv2.COLOR_RGB2BGR)
            
            # Kenali gesture dari tangan pertama
            gesture = self.recognize_gesture(detection_result.hand_landmarks[0])
            print(f"  ✓ Gesture teridentifikasi: {gesture}")
        else:
            print(f"  ✗ Tidak ada tangan terdeteksi")
        
        return image, gesture
    
    def process_all_images(self, image_folder):
        """Memproses semua gambar di folder"""
        folder_path = Path(image_folder)
        image_files = sorted(list(folder_path.glob("WIN_*.jpg")))
        
        if not image_files:
            print("Tidak ada gambar ditemukan!")
            return
        
        results = []
        
        print("=" * 70)
        print("         HAND GESTURE RECOGNITION - I LOVE YOU")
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
                
                # Ukuran gambar
                height, width = processed_image.shape[:2]
                
                # Tambahkan background untuk teks
                (text_width, text_height), baseline = cv2.getTextSize(text, font, 1.2, 2)
                
                # Background box
                cv2.rectangle(processed_image, 
                            (20, 20), 
                            (40 + text_width, 60 + text_height), 
                            (0, 0, 0), 
                            -1)
                
                # Border
                cv2.rectangle(processed_image, 
                            (20, 20), 
                            (40 + text_width, 60 + text_height), 
                            (0, 255, 0), 
                            2)
                
                # Teks
                cv2.putText(processed_image, text, (30, 50 + text_height), 
                           font, 1.2, (0, 255, 0), 2, cv2.LINE_AA)
                
                # Simpan hasil
                output_path = folder_path / f"result_{image_path.name}"
                cv2.imwrite(str(output_path), processed_image)
                
                results.append({
                    'file': image_path.name,
                    'gesture': gesture,
                    'output': output_path.name
                })
                
                print(f"  ✓ Hasil disimpan: {output_path.name}")
        
        # Tampilkan ringkasan
        print("\n" + "=" * 70)
        print("                     RINGKASAN HASIL")
        print("=" * 70)
        
        detected_letters = []
        for idx, result in enumerate(results, 1):
            print(f"\n{idx}. {result['file']}")
            print(f"   → Gesture: {result['gesture']}")
            print(f"   → Output: {result['output']}")
            
            # Ambil kata kunci untuk pesan
            if "I" in result['gesture'] and len(result['gesture']) < 10:
                detected_letters.append("I")
            elif "LOVE" in result['gesture']:
                detected_letters.append("LOVE")
            elif "YOU" in result['gesture']:
                detected_letters.append("YOU")
            else:
                detected_letters.append(result['gesture'])
        
        # Cek apakah membentuk "I LOVE YOU"
        message = " ".join(detected_letters)
        print("\n" + "=" * 70)
        print(f"           PESAN YANG TERDETEKSI: {message}")
        print("=" * 70)
        
        if "I" in detected_letters and "LOVE" in detected_letters and "YOU" in detected_letters:
            print("\n" + "🎉" * 20)
            print("     Sempurna! Anda berhasil membentuk pesan 'I LOVE YOU'!")
            print("🎉" * 20)
        else:
            print("\n📌 PANDUAN GESTURE:")
            print("   • 'I' → Hanya kelingking terentang")
            print("   • 'LOVE' → Ibu jari + telunjuk + kelingking terentang (ILY sign)")
            print("   • 'YOU' → Hanya telunjuk terentang (pointing)")
            print("\n💡 Tips: Pastikan gesture dibuat dengan jelas dan tangan terlihat penuh")


def main():
    print("\n" + "=" * 70)
    print("     HAND GESTURE RECOGNITION SYSTEM - I LOVE YOU")
    print("=" * 70)
    print("\nMemulai program...")
    
    # Folder tempat gambar berada
    image_folder = r"c:\Users\LENOVO\OneDrive\Documents\traking-hand"
    
    try:
        # Buat recognizer dan proses semua gambar
        recognizer = HandGestureRecognizer()
        recognizer.process_all_images(image_folder)
        
        print("\n" + "=" * 70)
        print("Program selesai! Silakan cek file result_*.jpg untuk melihat hasilnya.")
        print("=" * 70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
