# yolo_bytetrack_people_counter.py
from ultralytics import YOLO
import cv2
import time
import os
from db_handler import FirebaseHandler
from firebase_admin import db

# ---------- CONFIG ----------
MODEL_PATH = YOLO("C:/Users/raiha/VSCODE/runs/detect/exp_B_baseline12/weights/best.pt")
SOURCE = 0
TRACKER_CFG = "bytetrack.yaml"
CONF_THRES = 0.4
LINE_Y = 250
MIN_BOX_AREA_RATIO = 0.01

SAVE_DIR = r"C:\Users\raiha\VSCODE\TA\captures"
# ----------------------------

if not os.path.exists(SAVE_DIR):
    os.makedirs(SAVE_DIR)

# --- INITIALIZE YOLO & FIREBASE ---
model = YOLO(MODEL_PATH)
db_firebase = FirebaseHandler()

prev_centroid_y = {}
inside_ids = set()
in_count = 0
out_count = 0
prev_frame_time = time.time()


def handle_reset(event):
    global in_count, out_count, inside_ids, prev_centroid_y

    # Jika data di Firebase berubah jadi 0 (dari Flutter), reset memori Python
    if event.data == 0:
        in_count = 0
        out_count = 0
        inside_ids.clear()
        prev_centroid_y.clear()
        print("--- [INFO] Reset harian dideteksi! Counter lokal kembali ke 0. ---")


# Listener reset dari Firebase
db.reference('live_status/orang_masuk').listen(handle_reset)


def save_capture(frame, action, id_obj, in_count, out_count, inside_count, detected_count, fps, filename):
    """
    Simpan gambar capture.
    Return True jika file benar-benar berhasil tersimpan.
    """
    overlay = frame.copy()

    cv2.putText(overlay, f"ID: {id_obj} | {action}", (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

    cv2.putText(overlay, f"Detected: {detected_count}", (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)

    cv2.putText(overlay, f"In: {in_count}", (10, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

    cv2.putText(overlay, f"Out: {out_count}", (10, 160),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 3)

    cv2.putText(overlay, f"Inside: {inside_count}", (10, 200),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 255), 3)

    cv2.putText(overlay, f"FPS: {fps:.2f}", (10, 240),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 3)

    file_path = os.path.join(SAVE_DIR, filename)
    success = cv2.imwrite(file_path, overlay)

    if not success:
        print(f"[ERROR] Gagal simpan ke: {file_path}")
        return False

    # Validasi kecil untuk memastikan file benar-benar ada
    time.sleep(0.05)

    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
        print(f"[SUCCESS] Gambar tersimpan: {file_path}")
        return True

    print(f"[ERROR] File belum tersedia / ukuran 0 byte: {file_path}")
    return False


def draw_overlay(frame, in_count, out_count, detected_count, line_y, fps):
    h, w = frame.shape[:2]
    cv2.line(frame, (0, line_y), (w, line_y), (255, 0, 0), 2)

    cv2.putText(frame, f"Detected: {detected_count}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2)

    cv2.putText(frame, f"In: {in_count}", (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    cv2.putText(frame, f"Out: {out_count}", (10, 90),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 165, 255), 2)

    cv2.putText(frame, f"Inside: {len(inside_ids)}", (10, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 0.85, (0, 200, 255), 2)

    cv2.putText(frame, f"FPS: {fps:.2f}", (10, 150),
                cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 0), 2)

    return frame


# ---------- MAIN LOOP ----------
for result in model.track(
    source=SOURCE,
    stream=True,
    tracker=TRACKER_CFG,
    conf=CONF_THRES
):
    frame = result.orig_img.copy()
    current_time = time.time()
    fps = 1 / (current_time - prev_frame_time) if (current_time - prev_frame_time) > 0 else 0
    prev_frame_time = current_time

    h, w = frame.shape[:2]
    frame_area = h * w

    detected_count = 0

    if hasattr(result, "boxes") and len(result.boxes) > 0:
        for box in result.boxes:
            try:
                cls = int(box.cls[0])
            except Exception:
                continue

            # Hanya class person
            if cls != 0:
                continue

            detected_count += 1

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            box_area = (x2 - x1) * (y2 - y1)

            if box_area < (MIN_BOX_AREA_RATIO * frame_area):
                continue

            try:
                id_obj = int(box.id[0])
            except Exception:
                continue

            cy = int((y1 + y2) / 2)
            cx = int((x1 + x2) / 2)
            conf = float(box.conf[0])
            label = f"person {conf:.2f}"

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.circle(frame, (cx, cy), 3, (0, 0, 255), -1)

            prev_y = prev_centroid_y.get(id_obj)

            if prev_y is None:
                prev_centroid_y[id_obj] = cy
                continue

            # ---------- LOGIC: MASUK (Crossing Down) ----------
            if prev_y < LINE_Y and cy >= LINE_Y and (id_obj not in inside_ids):
                in_count += 1
                inside_ids.add(id_obj)

                timestamp = int(time.time() * 1000)
                image_name = f"in_{id_obj}_{timestamp}.jpg"

                # 1) simpan capture dulu
                saved = save_capture(
                    frame, "IN", id_obj,
                    in_count, out_count, len(inside_ids), detected_count, fps, image_name
                )

                # 2) baru update Firebase kalau file benar-benar sudah ada
                if saved:
                    db_firebase.update_detection(
                        event_type="masuk",
                        track_id=id_obj,
                        confidence=conf,
                        image_name=image_name
                    )
                else:
                    print(f"[SKIP FIREBASE] Capture IN gagal tersimpan: {image_name}")

            # ---------- LOGIC: KELUAR (Crossing Up) ----------
            elif prev_y > LINE_Y and cy <= LINE_Y and (id_obj in inside_ids):
                out_count += 1
                inside_ids.remove(id_obj)

                timestamp = int(time.time() * 1000)
                image_name = f"out_{id_obj}_{timestamp}.jpg"

                # 1) simpan capture dulu
                saved = save_capture(
                    frame, "OUT", id_obj,
                    in_count, out_count, len(inside_ids), detected_count, fps, image_name
                )

                # 2) baru update Firebase kalau file benar-benar sudah ada
                if saved:
                    db_firebase.update_detection(
                        event_type="keluar",
                        track_id=id_obj,
                        confidence=conf,
                        image_name=image_name
                    )
                else:
                    print(f"[SKIP FIREBASE] Capture OUT gagal tersimpan: {image_name}")

            prev_centroid_y[id_obj] = cy

    draw_overlay(frame, in_count, out_count, detected_count, LINE_Y, fps)

    cv2.imshow("YOLOv8 + ByteTrack People Counter", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cv2.destroyAllWindows()
