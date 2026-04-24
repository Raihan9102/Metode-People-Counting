from flask import Flask, send_from_directory, abort
from flask_cors import CORS
import os

app = Flask(__name__)

# Izinkan semua origin agar Flutter Web bisa load gambar (CORS preflight fix)
CORS(app, resources={r"/captures/*": {"origins": "*"}})

IMAGE_FOLDER = r"C:\Users\raiha\VSCODE\TA\captures"


@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    # Tambahan header CORS eksplisit sebagai fallback
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Cache-Control, Pragma, Content-Type"
    return response


@app.route('/captures/<path:filename>', methods=['GET', 'OPTIONS'])
def serve_image(filename):
    # Handle OPTIONS preflight request dari browser/Flutter Web
    if hasattr(__import__('flask'), 'request'):
        from flask import request
        if request.method == 'OPTIONS':
            return '', 204

    file_path = os.path.join(IMAGE_FOLDER, filename)

    print(f"--- Request masuk untuk file: {filename} ---")
    print(f"--- Full path: {file_path} ---")
    print(f"--- Exists: {os.path.isfile(file_path)} ---")

    if not os.path.isfile(file_path):
        print(f"--- 404 FILE NOT FOUND: {file_path} ---")
        abort(404)

    return send_from_directory(
        IMAGE_FOLDER,
        filename,
        conditional=False,
        max_age=0
    )


if __name__ == '__main__':
    if not os.path.exists(IMAGE_FOLDER):
        os.makedirs(IMAGE_FOLDER)

    print(f"Server berjalan! Folder capture: {IMAGE_FOLDER}")
    app.run(host='0.0.0.0', port=5000, debug=False)
