# yolo_bytetrack_people_counter.py
from ultralytics import YOLO
import cv2
import time
import numpy as np
import os
import firebase_admin
from datetime import datetime
from db_handler import FirebaseHandler # Pastikan file db_handler.py ada di folder yang sama
from firebase_admin import db # Tambahkan import db secara eksplisit

# ---------- CONFIG ----------
MODEL_PATH = "yolov8n.pt"
SOURCE = 0
TRACKER_CFG = "bytetrack.yaml"
CONF_THRES = 0.4
LINE_Y = 250
MIN_BOX_AREA_RATIO = 0.01
SAVE_DIR = "TA/captures"
# ----------------------------

os.makedirs(SAVE_DIR, exist_ok=True)

# --- INITIALIZE YOLO & FIREBASE ---
model = YOLO(MODEL_PATH)
db_firebase = FirebaseHandler() # Inisialisasi koneksi Firebase

prev_centroid_y = {}
inside_ids = set()
in_count = 0
out_count = 0


def handle_reset(event):
    global in_count, out_count, inside_ids
    # Jika data di Firebase berubah jadi 0 (dari Flutter), reset memori Python
    if event.data == 0:
        in_count = 0
        out_count = 0
        inside_ids.clear()
        print("--- [INFO] Reset harian dideteksi! Memori Python di-reset. ---")

# Tetap menggunakan path sesuai kodingan asli Anda
db.reference('live_status/orang_masuk').listen(handle_reset)

def save_capture(frame, action, id_obj, in_c, out_c, inside_c, det_c, file_name):
    # Nama file sekarang dinamis berdasarkan parameter file_name
    filepath = os.path.join(SAVE_DIR, file_name)
    
    annotated_frame = frame.copy()
    # Tambahkan overlay teks pada hasil capture
    cv2.putText(annotated_frame, f"ID: {id_obj} | {action}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    cv2.imwrite(filepath, annotated_frame)
    print(f"--- [SAVE] Capture lokal disimpan: {filepath}")

def draw_overlay(frame, in_c, out_c, det_c, line_y):
    h, w, _ = frame.shape
    # Garis batas (Line)
    cv2.line(frame, (0, line_y), (w, line_y), (0, 0, 255), 2)
    # Status Count
    cv2.putText(frame, f"IN: {in_c}  OUT: {out_c}  INSIDE: {in_c - out_c}", (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

cap = cv2.VideoCapture(SOURCE)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Inference YOLO dengan ByteTrack
    results = model.track(frame, persist=True, tracker=TRACKER_CFG, conf=CONF_THRES, verbose=False)

    detected_count = 0

    if results[0].boxes.id is not None:
        boxes = results[0].boxes.xyxy.cpu().numpy()
        ids = results[0].boxes.id.cpu().numpy().astype(int)
        confs = results[0].boxes.conf.cpu().numpy()

        for box, id_obj, conf in zip(boxes, ids, confs):
            x1, y1, x2, y2 = box
            cx, cy = int((x1 + x2) / 2), int((y1 + y2) / 2)
            detected_count += 1

            # Draw box & ID
            cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (255, 0, 0), 2)
            cv2.putText(frame, f"ID:{id_obj}", (int(x1), int(y1)-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 2)

            # Logic Tracking untuk Crossing Line
            if id_obj in prev_centroid_y:
                prev_y = prev_centroid_y[id_obj]

                # ---------- LOGIC: MASUK (Crossing Down) ----------
                if prev_y < LINE_Y and cy >= LINE_Y and (id_obj not in inside_ids):
                    in_count += 1
                    inside_ids.add(id_obj)

                    # Buat identitas nama file untuk Flask
                    timestamp = int(time.time())
                    image_name = f"in_{id_obj}_{timestamp}.jpg"

                    # Update Firebase (Kirim metadata saja)
                    db_firebase.update_detection(
                        event_type="masuk", 
                        track_id=id_obj, 
                        confidence=conf,
                        image_name=image_name # Field baru untuk referensi Flask
                    )

                    # Simpan Capture ke Lokal
                    save_capture(frame, "IN", id_obj,
                                 in_count, out_count, len(inside_ids), detected_count, image_name)

                # ---------- LOGIC: KELUAR (Crossing Up) ----------
                elif prev_y > LINE_Y and cy <= LINE_Y and (id_obj in inside_ids):
                    out_count += 1
                    inside_ids.remove(id_obj)

                    # Buat identitas nama file untuk Flask
                    timestamp = int(time.time())
                    image_name = f"out_{id_obj}_{timestamp}.jpg"

                    # Update Firebase (Kirim metadata saja)
                    db_firebase.update_detection(
                        event_type="keluar", 
                        track_id=id_obj, 
                        confidence=conf,
                        image_name=image_name # Field baru untuk referensi Flask
                    )

                    # Simpan Capture ke Lokal
                    save_capture(frame, "OUT", id_obj,
                                 in_count, out_count, len(inside_ids), detected_count, image_name)

            prev_centroid_y[id_obj] = cy

    # Draw Overlay info
    draw_overlay(frame, in_count, out_count, detected_count, LINE_Y)

    cv2.imshow("YOLOv8 + ByteTrack People Counter", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()