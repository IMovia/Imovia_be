from flask import Blueprint
from domain.media.media_controller import create_media

media_bp = Blueprint("media", __name__)

media_bp.route("", methods=["POST"])(create_media)