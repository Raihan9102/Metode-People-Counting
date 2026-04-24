import os
import firebase_admin
from firebase_admin import credentials, db

# Mencari lokasi folder tempat skrip ini berada
base_dir = os.path.dirname(os.path.abspath(__file__))
cert_path = os.path.join(base_dir, "serviceAccountKey.json")

# Gunakan cert_path yang baru dibuat
cred = credentials.Certificate(cert_path)
firebase_admin.initialize_app(cred, {
    'databaseURL': 'https://peoplecounting-e8ddf-default-rtdb.asia-southeast1.firebasedatabase.app/'
})

LIVE_REF = db.reference("live_status")
EVENTS_REF = db.reference("events")
DAILY_REF = db.reference("history_daily")
HOURLY_REF = db.reference("history_hourly")
USERS_REF = db.reference('users')

user_id = "uid_002"
USERS_REF.child(user_id).set({
    "name": "Thaffan",
    "email": "Thaffan@mail.com",
    "role": "admin",
    "created_at": 1777028822
})


LIVE_REF.update({
    "orang_masuk": 3,
    "orang_keluar": 0,
    "orang_didalam": 2,
    "last_detected_at": 1772400200
})

EVENTS_REF.push({
    "type": "masuk",
    "detected_at": 1772400200
})

history_ref = db.reference("history_daily/2026-04-05")
history_ref.update({
    "total_masuk": 3,
    "updated_at": 1772400200
})

history_hourly_ref = db.reference("history_hourly/2026-04-05/08")
history_hourly_ref.set(1)