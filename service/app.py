import os
import tempfile
from urllib.parse import urlparse

import requests
from flask import Flask, request, jsonify

from storage import CloudPhotoStorage

app = Flask(__name__)
storage = CloudPhotoStorage()

PUBLIC_BASE = os.environ["PUBLIC_BASE"].rstrip("/")


def error(code, message, status):
    return jsonify({
        "error": {
            "code": code,
            "message": message
        }
    }), status


def photo_response(photo_id, name):
    return {
        "id": photo_id,
        "name": name,
        "url": f"{PUBLIC_BASE}/photos/{photo_id}"
    }


@app.errorhandler(ValueError)
def not_found(exc):
    return error("NOT_FOUND", str(exc), 404)


@app.errorhandler(404)
def route_not_found(exc):
    return error("NOT_FOUND", "Ресурс не найден", 404)


@app.errorhandler(Exception)
def internal_error(exc):
    app.logger.exception("Ошибка обработки запроса")
    return error(
        "INTERNAL_ERROR",
        "Внутренняя ошибка сервиса",
        500
    )


@app.post("/albums")
def add_album():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error("BAD_REQUEST", "Некорректный JSON", 400)

    name = data.get("name")

    if not isinstance(name, str) or not name.strip():
        return error("BAD_REQUEST", "Укажите name", 400)

    album_id = storage.add_album(name)

    return jsonify({
        "id": album_id,
        "name": name
    }), 201


@app.get("/albums")
def list_albums():
    albums = storage.list_albums()

    return jsonify({
        "albums": sorted(albums, key=lambda a: a["id"])
    }), 200


@app.post("/albums/<album_id>/photos")
def add_photo(album_id):
    storage._require_album(album_id)

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error("BAD_REQUEST", "Некорректный JSON", 400)

    name = data.get("photo")
    url = data.get("url")

    if not isinstance(name, str) or not name.strip():
        return error("BAD_REQUEST", "Укажите photo", 400)

    if not isinstance(url, str):
        return error("BAD_REQUEST", "Укажите url", 400)

    try:
        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            return error("BAD_REQUEST", "Некорректный URL", 400)

    except ValueError:
        return error("BAD_REQUEST", "Некорректный URL", 400)

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

    except requests.RequestException:
        return error(
            "BAD_GATEWAY",
            "Не удалось скачать фотографию",
            502
        )

    content_type = response.headers.get(
        "Content-Type", ""
    ).split(";")[0].strip().lower()

    if content_type != "image/jpeg":
        return error(
            "UNSUPPORTED_MEDIA_TYPE",
            "Поддерживаются только JPEG-изображения",
            415
        )

    with tempfile.NamedTemporaryFile(suffix=".jpg") as file:
        file.write(response.content)
        file.flush()

        photo_id = storage.add_photo(
            album_id,
            name,
            file.name
        )

    return jsonify(photo_response(photo_id, name)), 201


@app.get("/albums/<album_id>/photos")
def list_photos(album_id):
    storage._require_album(album_id)

    album_name = storage._read_text(f"albums/{album_id}")

    photos = storage.list_photos(album_id)

    return jsonify({
        "id": album_id,
        "name": album_name,
        "photos": [
            photo_response(photo["id"], photo["name"])
            for photo in photos
        ]
    }), 200


@app.delete("/albums/<album_id>/photos/<photo_id>")
def delete_photo(album_id, photo_id):
    storage.delete_photo(album_id, photo_id)
    return "", 204


@app.delete("/albums/<album_id>")
def delete_album(album_id):
    storage.delete_album(album_id)
    return "", 204


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "8080"))
    )