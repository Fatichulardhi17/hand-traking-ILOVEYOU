# -*- coding: utf-8 -*-
"""
Script untuk melihat hasil deteksi hand gesture
Menampilkan gambar hasil dengan label gesture
"""

import cv2
from pathlib import Path
import sys

def view_results(folder_path):
    """Tampilkan hasil deteksi satu per satu"""
    folder = Path(folder_path)
    result_files = sorted(list(folder.glob("mediapipe_result_*.jpg")))
    
    if not result_files:
        print("Tidak ada file hasil ditemukan!")
        print("Jalankan dulu: python hand_tracking_mediapipe.py")
        return
    
    print("=" * 70)
    print("          VIEWER - HASIL HAND GESTURE RECOGNITION")
    print("=" * 70)
    print(f"\nDitemukan {len(result_files)} hasil deteksi\n")
    print("Tekan tombol apa saja untuk lanjut ke gambar berikutnya")
    print("Tekan 'Q' atau 'ESC' untuk keluar")
    print("=" * 70 + "\n")
    
    for idx, result_file in enumerate(result_files, 1):
        print(f"[{idx}/{len(result_files)}] Menampilkan: {result_file.name}")
        
        # Baca gambar
        image = cv2.imread(str(result_file))
        if image is None:
            print(f"  Error: Gagal membaca {result_file.name}")
            continue
        
        # Resize jika terlalu besar
        height, width = image.shape[:2]
        max_width = 1024
        if width > max_width:
            ratio = max_width / width
            new_width = max_width
            new_height = int(height * ratio)
            image = cv2.resize(image, (new_width, new_height))
        
        # Tambahkan info di bawah
        info_text = f"Gambar {idx}/{len(result_files)} - {result_file.name}"
        cv2.putText(image, info_text, (10, height - 20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Tampilkan
        cv2.imshow('Hand Gesture Recognition Results', image)
        
        # Tunggu input
        key = cv2.waitKey(0) & 0xFF
        
        # Jika Q atau ESC, keluar
        if key == ord('q') or key == ord('Q') or key == 27:
            print("\nKeluar dari viewer...")
            break
    
    cv2.destroyAllWindows()
    print("\nSelesai!")


def create_comparison(folder_path):
    """Buat gambar perbandingan original vs hasil"""
    folder = Path(folder_path)
    
    originals = sorted(list(folder.glob("WIN_*.jpg")))
    results = sorted(list(folder.glob("mediapipe_result_*.jpg")))
    
    if len(originals) != len(results):
        print("Jumlah gambar original dan hasil tidak sama!")
        return
    
    print("\nMembuat gambar perbandingan...")
    
    for orig, result in zip(originals, results):
        print(f"  Memproses: {orig.name}")
        
        img_orig = cv2.imread(str(orig))
        img_result = cv2.imread(str(result))
        
        if img_orig is None or img_result is None:
            print(f"    Error membaca gambar")
            continue
        
        # Resize ke ukuran yang sama
        height = min(img_orig.shape[0], img_result.shape[0])
        width = min(img_orig.shape[1], img_result.shape[1])
        
        img_orig = cv2.resize(img_orig, (width, height))
        img_result = cv2.resize(img_result, (width, height))
        
        # Gabungkan horizontal
        comparison = cv2.hconcat([img_orig, img_result])
        
        # Tambahkan label
        cv2.putText(comparison, "ORIGINAL", (20, 40),
                   cv2.FONT_HERSHEY_DUPLEX, 1, (255, 255, 255), 2)
        cv2.putText(comparison, "DETECTED", (width + 20, 40),
                   cv2.FONT_HERSHEY_DUPLEX, 1, (0, 255, 0), 2)
        
        # Simpan
        output_name = f"comparison_{orig.name}"
        output_path = folder / output_name
        cv2.imwrite(str(output_path), comparison)
        print(f"    Saved: {output_name}")
    
    print("\nSelesai membuat perbandingan!")
    print("File: comparison_*.jpg")


def main():
    folder = r"c:\Users\LENOVO\OneDrive\Documents\traking-hand"
    
    print("\n" + "=" * 70)
    print("     HAND GESTURE RECOGNITION - RESULT VIEWER")
    print("=" * 70)
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "compare":
            create_comparison(folder)
        else:
            view_results(folder)
    else:
        print("\nPilih mode:")
        print("1. View hasil deteksi (satu per satu)")
        print("2. Buat gambar perbandingan (original vs detected)")
        print("\nAtau jalankan langsung:")
        print("  python view_results.py view")
        print("  python view_results.py compare")
        
        choice = input("\nPilihan (1/2): ").strip()
        
        if choice == "1":
            view_results(folder)
        elif choice == "2":
            create_comparison(folder)
        else:
            print("Pilihan tidak valid!")


if __name__ == "__main__":
    main()
