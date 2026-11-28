# -*- coding: utf-8 -*-
"""
Hand Tracking Realtime - I LOVE YOU
Deteksi gesture tangan secara realtime menggunakan webcam
"""

import cv2
import numpy as np
import urllib.request
import os
import sys
from datetime import datetime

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
    print("Install dengan: pip install mediapipe opencv-python")
    exit(1)


class RealtimeHandGestureRecognizer:
    def __init__(self):
        """Inisialisasi realtime hand detector"""
        print("Menginisialisasi MediaPipe Hand Landmarker...")
        self.model_path = self.download_model()
        
        # Setup hand landmarker untuk video mode
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.5,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        print("[OK] MediaPipe siap!\n")
        
        # Tracking message
        self.detected_letters = []
        self.last_gesture = ""
        self.gesture_hold_time = 0
        self.gesture_threshold = 30  # frames untuk konfirmasi gesture
        
        # Colors
        self.COLOR_GREEN = (0, 255, 0)
        self.COLOR_RED = (0, 0, 255)
        self.COLOR_BLUE = (255, 0, 0)
        self.COLOR_YELLOW = (0, 255, 255)
        self.COLOR_WHITE = (255, 255, 255)
        self.COLOR_BLACK = (0, 0, 0)
    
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
            
            cv2.line(image, start_px, end_px, self.COLOR_GREEN, 2)
        
        # Gambar landmark points
        for idx, landmark in enumerate(hand_landmarks):
            px = int(landmark.x * width)
            py = int(landmark.y * height)
            
            # Warna berbeda untuk fingertips
            if idx in [4, 8, 12, 16, 20]:  # Tips
                cv2.circle(image, (px, py), 6, self.COLOR_RED, -1)
                cv2.circle(image, (px, py), 8, self.COLOR_WHITE, 2)
            else:
                cv2.circle(image, (px, py), 4, self.COLOR_BLUE, -1)
                cv2.circle(image, (px, py), 6, self.COLOR_WHITE, 1)
        
        return image
    
    def is_finger_extended(self, landmarks, finger_tip_id, finger_pip_id):
        """Cek apakah jari terentang"""
        tip = landmarks[finger_tip_id]
        pip = landmarks[finger_pip_id]
        return tip.y < pip.y
    
    def recognize_gesture(self, hand_landmarks):
        """Mengenali gesture tangan"""
        if not hand_landmarks:
            return "No Hand", 0, {}
        
        # Landmark IDs
        WRIST = 0
        THUMB_IP = 3
        THUMB_TIP = 4
        INDEX_PIP = 6
        INDEX_TIP = 8
        MIDDLE_PIP = 10
        MIDDLE_TIP = 12
        RING_PIP = 14
        RING_TIP = 16
        PINKY_PIP = 18
        PINKY_TIP = 20
        
        # Cek jari terentang
        wrist_x = hand_landmarks[WRIST].x
        thumb_tip_x = hand_landmarks[THUMB_TIP].x
        thumb_ip_x = hand_landmarks[THUMB_IP].x
        
        # Thumb horizontal check
        if thumb_tip_x < wrist_x:  # Right hand
            thumb_extended = thumb_tip_x < thumb_ip_x
        else:  # Left hand
            thumb_extended = thumb_tip_x > thumb_ip_x
        
        # Other fingers vertical check
        index_extended = self.is_finger_extended(hand_landmarks, INDEX_TIP, INDEX_PIP)
        middle_extended = self.is_finger_extended(hand_landmarks, MIDDLE_TIP, MIDDLE_PIP)
        ring_extended = self.is_finger_extended(hand_landmarks, RING_TIP, RING_PIP)
        pinky_extended = self.is_finger_extended(hand_landmarks, PINKY_TIP, PINKY_PIP)
        
        extended_count = sum([thumb_extended, index_extended, middle_extended, ring_extended, pinky_extended])
        
        finger_status = {
            'thumb': thumb_extended,
            'index': index_extended,
            'middle': middle_extended,
            'ring': ring_extended,
            'pinky': pinky_extended
        }
        
        # Gesture recognition
        # LOVE (ILY sign) - thumb, index, pinky
        if thumb_extended and index_extended and pinky_extended and not middle_extended and not ring_extended:
            return "LOVE", extended_count, finger_status
        
        # I - only pinky
        if pinky_extended and not index_extended and not middle_extended and not ring_extended and not thumb_extended:
            return "I", extended_count, finger_status
        
        # YOU - index pointing
        if index_extended and not middle_extended and not ring_extended and not pinky_extended:
            return "YOU", extended_count, finger_status
        
        # Peace/Victory
        if index_extended and middle_extended and not ring_extended and not pinky_extended and not thumb_extended:
            return "Peace", extended_count, finger_status
        
        # Open hand
        if extended_count == 5:
            return "Open", extended_count, finger_status
        
        # Three fingers (might be LOVE)
        if extended_count == 3:
            if thumb_extended and index_extended and pinky_extended:
                return "LOVE", extended_count, finger_status
        
        return "Unknown", extended_count, finger_status
    
    def draw_ui(self, frame, gesture, finger_count, fps):
        """Gambar UI pada frame"""
        height, width, _ = frame.shape
        
        # Top panel - Gesture info
        cv2.rectangle(frame, (0, 0), (width, 120), self.COLOR_BLACK, -1)
        cv2.rectangle(frame, (0, 0), (width, 120), self.COLOR_GREEN, 3)
        
        # Gesture text
        gesture_color = self.COLOR_GREEN if gesture in ["I", "LOVE", "YOU"] else self.COLOR_WHITE
        cv2.putText(frame, f"Gesture: {gesture}", (20, 50), 
                   cv2.FONT_HERSHEY_DUPLEX, 1.5, gesture_color, 3)
        
        cv2.putText(frame, f"Fingers: {finger_count}", (20, 90), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, self.COLOR_YELLOW, 2)
        
        # FPS
        cv2.putText(frame, f"FPS: {fps:.1f}", (width - 150, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, self.COLOR_YELLOW, 2)
        
        # Bottom panel - Collected message
        cv2.rectangle(frame, (0, height - 100), (width, height), self.COLOR_BLACK, -1)
        cv2.rectangle(frame, (0, height - 100), (width, height), self.COLOR_BLUE, 3)
        
        message = " ".join(self.detected_letters) if self.detected_letters else "[ Waiting... ]"
        cv2.putText(frame, f"Message: {message}", (20, height - 60), 
                   cv2.FONT_HERSHEY_DUPLEX, 1.2, self.COLOR_GREEN, 2)
        
        # Progress bar for gesture hold
        if gesture in ["I", "LOVE", "YOU"]:
            progress = min(self.gesture_hold_time / self.gesture_threshold, 1.0)
            bar_width = int((width - 40) * progress)
            cv2.rectangle(frame, (20, height - 30), (20 + bar_width, height - 15), 
                         self.COLOR_GREEN, -1)
            cv2.rectangle(frame, (20, height - 30), (width - 20, height - 15), 
                         self.COLOR_WHITE, 2)
        
        # Instructions
        cv2.putText(frame, "Hold gesture for 1 sec to record", (width - 400, height - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, self.COLOR_WHITE, 1)
        
        return frame
    
    def draw_gesture_guide(self, frame):
        """Gambar panduan gesture di sisi kanan"""
        height, width, _ = frame.shape
        
        # Panel kanan
        panel_x = width - 300
        cv2.rectangle(frame, (panel_x, 130), (width, height - 110), (40, 40, 40), -1)
        cv2.rectangle(frame, (panel_x, 130), (width, height - 110), self.COLOR_YELLOW, 2)
        
        # Title
        cv2.putText(frame, "GESTURE GUIDE", (panel_x + 20, 160), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, self.COLOR_YELLOW, 2)
        
        # Guides
        guides = [
            ("I: Pinky only", 200),
            ("", 220),
            ("LOVE: Thumb +", 260),
            ("  Index + Pinky", 280),
            ("  (ILY sign)", 300),
            ("", 320),
            ("YOU: Index point", 360),
            ("", 380),
            ("", 400),
            ("Press 'C' to", 440),
            ("clear message", 460),
            ("", 480),
            ("Press 'S' to", 520),
            ("save screenshot", 540),
            ("", 560),
            ("Press 'Q' to quit", 600),
        ]
        
        for text, y in guides:
            cv2.putText(frame, text, (panel_x + 20, y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, self.COLOR_WHITE, 1)
        
        return frame
    
    def process_frame(self, frame, timestamp_ms):
        """Process single frame"""
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # Detect hands
        detection_result = self.detector.detect_for_video(mp_image, timestamp_ms)
        
        gesture = "No Hand"
        finger_count = 0
        
        # Process detection
        if detection_result.hand_landmarks:
            # Draw landmarks
            for hand_landmarks in detection_result.hand_landmarks:
                frame = self.draw_landmarks(frame, hand_landmarks)
            
            # Recognize gesture
            gesture, finger_count, finger_status = self.recognize_gesture(
                detection_result.hand_landmarks[0]
            )
            
            # Track gesture for recording
            if gesture in ["I", "LOVE", "YOU"]:
                if gesture == self.last_gesture:
                    self.gesture_hold_time += 1
                    
                    # Record gesture if held long enough
                    if self.gesture_hold_time >= self.gesture_threshold:
                        if gesture not in self.detected_letters:
                            self.detected_letters.append(gesture)
                            print(f"[RECORDED] Gesture '{gesture}' added to message!")
                        self.gesture_hold_time = 0
                else:
                    self.last_gesture = gesture
                    self.gesture_hold_time = 0
            else:
                self.gesture_hold_time = 0
        else:
            self.last_gesture = ""
            self.gesture_hold_time = 0
        
        return frame, gesture, finger_count
    
    def run(self):
        """Run realtime detection"""
        print("=" * 70)
        print("         REALTIME HAND GESTURE RECOGNITION - I LOVE YOU")
        print("=" * 70)
        print("\n[INFO] Membuka kamera...")
        
        # Open camera
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("[ERROR] Tidak dapat membuka kamera!")
            print("Pastikan webcam terhubung dan tidak digunakan aplikasi lain.")
            return
        
        # Set camera properties
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        cap.set(cv2.CAP_PROP_FPS, 30)
        
        actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"[OK] Kamera terbuka: {actual_width}x{actual_height}")
        print("\nKONTROL:")
        print("  [C] - Clear message")
        print("  [S] - Save screenshot")
        print("  [Q] - Quit")
        print("\nHold gesture selama 1 detik untuk merekam!")
        print("=" * 70 + "\n")
        
        # FPS calculation
        import time
        fps = 0
        frame_count = 0
        start_time = time.time()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                print("[ERROR] Gagal membaca frame dari kamera!")
                break
            
            # Flip horizontal (mirror)
            frame = cv2.flip(frame, 1)
            
            # Get timestamp in milliseconds
            timestamp_ms = int(cap.get(cv2.CAP_PROP_POS_MSEC))
            if timestamp_ms == 0:
                timestamp_ms = int(time.time() * 1000)
            
            # Process frame
            frame, gesture, finger_count = self.process_frame(frame, timestamp_ms)
            
            # Calculate FPS
            frame_count += 1
            if frame_count >= 10:
                end_time = time.time()
                fps = frame_count / (end_time - start_time)
                frame_count = 0
                start_time = time.time()
            
            # Draw UI
            frame = self.draw_ui(frame, gesture, finger_count, fps)
            frame = self.draw_gesture_guide(frame)
            
            # Show frame
            cv2.imshow('Hand Gesture Recognition - I LOVE YOU', frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == ord('Q') or key == 27:  # Q or ESC
                print("\n[INFO] Keluar dari program...")
                break
            elif key == ord('c') or key == ord('C'):  # Clear
                self.detected_letters = []
                print("[INFO] Message cleared!")
            elif key == ord('s') or key == ord('S'):  # Save screenshot
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.jpg"
                cv2.imwrite(filename, frame)
                print(f"[SAVED] Screenshot: {filename}")
        
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        
        # Final message
        print("\n" + "=" * 70)
        print("                     FINAL MESSAGE")
        print("=" * 70)
        
        if self.detected_letters:
            message = " ".join(self.detected_letters)
            print(f"\nYour message: {message}\n")
            
            if "I" in self.detected_letters and "LOVE" in self.detected_letters and "YOU" in self.detected_letters:
                print("=" * 70)
                print("     PERFECT! You successfully spelled 'I LOVE YOU'!")
                print("=" * 70)
        else:
            print("\nNo message recorded.")
        
        print("\nTerima kasih sudah menggunakan program ini!")
        print("=" * 70 + "\n")


def main():
    print("\n" + "=" * 70)
    print("     REALTIME HAND GESTURE RECOGNITION - I LOVE YOU")
    print("=" * 70)
    print("\nMemulai program...")
    print("Metode: MediaPipe Hand Landmarker (Realtime)\n")
    
    try:
        recognizer = RealtimeHandGestureRecognizer()
        recognizer.run()
    except KeyboardInterrupt:
        print("\n\n[INFO] Program dihentikan oleh user (Ctrl+C)")
    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
