from flask import request, jsonify
from domain.media.media_service import predict_image
from domain.media.media_service import predict_video

def create_media():
    user = request.form.get("name")
    image = request.files.get("image")
    video = request.files.get("video")

    level = request.args.get("level") or request.form.get("Level") 
    print(image)
    if not image and not video:
        return jsonify({"error": "Image or video is required"}), 400

    # === panggil service AI ===
    if(image):
        ai_result = predict_image(image, level)

    if(video):
        ai_result = predict_video(video, level)

    return jsonify({
        "username": user,
        "data": ai_result
    }), 200
