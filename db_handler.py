import firebase_admin
from firebase_admin import credentials, db
import time
from datetime import datetime
import os

class FirebaseHandler:
    def __init__(self):
        # Path absolut agar tidak error FileNotFoundError
        base_dir = os.path.dirname(os.path.abspath(__file__))
        cert_path = os.path.join(base_dir, "serviceAccountKey.json")
        
        if not firebase_admin._apps:
            cred = credentials.Certificate(cert_path)
            firebase_admin.initialize_app(cred, {
                'databaseURL': 'https://peoplecounting-e8ddf-default-rtdb.asia-southeast1.firebasedatabase.app/'
            })
        
        self.live_ref = db.reference("live_status")
        self.events_ref = db.reference("events")
        self.daily_ref = db.reference("history_daily")
        self.hourly_ref = db.reference("history_hourly")

    def update_detection(self, event_type, track_id, confidence, image_name):
        """
        Dipanggil saat YOLO mendeteksi orang melewati garis.
        image_name dikirim agar Flutter bisa memanggil gambar via Flask di jaringan lokal.
        """
        now = int(time.time())
        date_str = datetime.now().strftime('%Y-%m-%d')
        hour_str = datetime.now().strftime('%H')

        # 1. Update Live Status
        def transform_live(current):
            if current is None: 
                current = {"orang_masuk": 0, "orang_keluar": 0, "orang_didalam": 0}
            
            if event_type == "masuk":
                current["orang_masuk"] = current.get("orang_masuk", 0) + 1
                current["orang_didalam"] = current.get("orang_didalam", 0) + 1
            elif event_type == "keluar":
                current["orang_keluar"] = current.get("orang_keluar", 0) + 1
                current["orang_didalam"] = max(0, current.get("orang_didalam", 0) - 1)
            
            current["last_detected_at"] = now
            return current
        
        self.live_ref.transaction(transform_live)

        # 2. Log Event (Push ID unik)
        # Menambahkan 'image_name' sebagai referensi untuk aplikasi mengambil gambar dari lokal
        self.events_ref.push({
            "type": event_type,
            "track_id": int(track_id),
            "confidence": round(float(confidence), 2),
            "image_name": image_name,
            "detected_at": now
        })

        # 3. Update History Daily
        daily_node = self.daily_ref.child(date_str)
        def transform_daily(current):
            if current is None: 
                current = {"total_masuk": 0, "total_keluar": 0, "updated_at": 0}
            
            if event_type == "masuk":
                current["total_masuk"] = current.get("total_masuk", 0) + 1
            else:
                current["total_keluar"] = current.get("total_keluar", 0) + 1
            
            current["updated_at"] = now
            return current

        daily_node.transaction(transform_daily)

        # 4. Update History Hourly
        hourly_node = self.hourly_ref.child(date_str).child(hour_str)
        def transform_hourly(current):
            if current is None:
                current = {"masuk": 0, "keluar": 0}
            
            if event_type == "masuk":
                current["masuk"] = current.get("masuk", 0) + 1
            else:
                current["keluar"] = current.get("keluar", 0) + 1
            return current

        hourly_node.transaction(transform_hourly)