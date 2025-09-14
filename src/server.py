# from flask import Flask
# from domain.media.media_route import media_bp
# from config.database import db

# def create_app():
#     app = Flask(__name__)
#     app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB

#     # Connect database dengan app context
#     with app.app_context():
#         if db.is_closed():
#             db.connect()

#     # Tutup koneksi saat app context selesai
#     @app.teardown_appcontext
#     def close_db(exc):
#         if not db.is_closed():
#             db.close()

#     app.register_blueprint(media_bp, url_prefix="/media")
#     return app

# if __name__ == "__main__":
#     app = create_app()
#     app.run(debug=True, host="0.0.0.0", port=5000)


# import os
# from datetime import datetime
# from flask import Flask, request, jsonify
# from werkzeug.utils import secure_filename

# app = Flask(__name__)
# app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB

# # Folder video
# VIDEO_DIR = "public/video"
# os.makedirs(VIDEO_DIR, exist_ok=True)  # pastikan folder ada

# @app.route("/upload", methods=["POST"])
# def upload():
#     video = request.files.get("video")
#     print("video object:", video)

#     if not video:
#         return jsonify({"error": "No video provided"}), 400

#     # sanitize filename
#     filename = secure_filename(video.filename)
#     timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
#     new_filename = f"{timestamp}_{filename}"

#     # full path
#     file_path = os.path.join(VIDEO_DIR, new_filename)

#     # simpan file
#     video.save(file_path)
#     print("Saved video to:", file_path)

#     return jsonify({
#         "message": "Upload success",
#         "filename": new_filename,
#         "path": file_path
#     }), 201

# if __name__ == "__main__":
#     app.run(debug=True)

from flask import Flask
from flask_cors import CORS  # ⬅️ import ini
from domain.media.media_route import media_bp
from config.database import db

def create_app():
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50 MB

    # Izinkan CORS untuk semua origin (atau bisa dibatasi ke http://localhost:5173 saja)
    CORS(app, resources={r"/*": {"origins": "http://localhost:8081"}})

    # Connect database dengan app context
    with app.app_context():
        if db.is_closed():
            db.connect()

    # Tutup koneksi saat app context selesai
    @app.teardown_appcontext
    def close_db(exc):
        if not db.is_closed():
            db.close()

    app.register_blueprint(media_bp, url_prefix="/media")
    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
