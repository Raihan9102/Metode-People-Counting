from ultralytics import YOLO
import cv2
import os

# 1. Load Model YOLOv8n Default
model = YOLO("yolov8n.pt")

# --- BAGIAN 1: Validasi (Opsional) ---
print("--- Memulai Validasi Model (Dataset COCO8) ---")
try:
    metrics = model.val(data='coco8.yaml') 
    print(f"\nHasil Evaluasi mAP50: {metrics.box.map50:.4f}")
    print("-" * 30)
except Exception as e:
    print(f"Skip Validasi: {e}")

# --- BAGIAN 2: Inferensi & Auto-Fit Window ---
img_path = 'TA/occlusion_dataset/coba9.jpeg'

if not os.path.exists(img_path):
    print(f"\n[!] Error: File '{img_path}' tidak ditemukan.")
else:
    results = model.predict(source=img_path, classes=[0], conf=0.25)

    for result in results:
        count = len(result.boxes)
        print(f"\nJumlah orang terdeteksi: {count}")
        
        # Ambil gambar hasil deteksi (ukuran asli)
        annotated_frame = result.plot(line_width=2)
        
        # --- TEKNIK AUTO-FIT WINDOW ---
        window_name = "YOLOv8 Detection - Auto Fit"
        
        # Buat jendela yang bisa di-resize manual
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)
        
        # Set ukuran default jendela agar tidak memenuhi layar (misal: lebar 800px)
        # Tinggi (height) akan menyesuaikan aspek rasio secara otomatis oleh OpenCV
        cv2.resizeWindow(window_name, 800, 600)
        
        # Tampilkan gambar
        cv2.imshow(window_name, annotated_frame)
        
        print("TIPS: Kamu bisa tarik ujung jendela gambar dengan mouse jika ingin memperbesar/kecil.")
        print("Tekan tombol apa saja untuk keluar...")
        
        cv2.waitKey(0)
        cv2.destroyAllWindows()
        
        # Tetap simpan hasil asli (high quality)
        cv2.imwrite('hasil_deteksi_full.jpg', annotated_frame)