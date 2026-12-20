import os
import mimetypes
from pathlib import Path

import boto3
from botocore.exceptions import ClientError
from uuid6 import uuid7


class CloudPhotoStorage:

    def __init__(self):
        self.meta_bucket = os.environ["META_BUCKET"]
        self.photos_bucket = os.environ["PHOTOS_BUCKET"]

        self.s3 = boto3.client(
            "s3",
            endpoint_url="https://storage.yandexcloud.net",
            region_name="ru-central1",
            aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
            aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"]
        )

    def _exists(self, bucket, key):
        try:
            self.s3.head_object(Bucket=bucket, Key=key)
            return True
        except ClientError as error:
            code = error.response["Error"]["Code"]

            if code in ("404", "NoSuchKey", "NotFound"):
                return False

            raise

    def _require_album(self, album_id):
        if not self._exists(
            self.meta_bucket, f"albums/{album_id}"
        ):
            raise ValueError(f"Альбом {album_id} не найден")

    def _read_text(self, key):
        response = self.s3.get_object(
            Bucket=self.meta_bucket,
            Key=key
        )

        with response["Body"] as body:
            return body.read().decode("utf-8")

    def _write_text(self, key, text):
        self.s3.put_object(
            Bucket=self.meta_bucket,
            Key=key,
            Body=text.encode("utf-8"),
            ContentType="text/plain; charset=utf-8"
        )

    def _list_keys(self, prefix):
        paginator = self.s3.get_paginator("list_objects_v2")

        for page in paginator.paginate(
            Bucket=self.meta_bucket,
            Prefix=prefix
        ):
            for obj in page.get("Contents", []):
                yield obj["Key"]

    def add_album(self, name):
        album_id = str(uuid7())

        self._write_text(
            f"albums/{album_id}",
            name
        )

        return album_id

    def list_albums(self):
        result = []

        for key in self._list_keys("albums/"):
            album_id = key.split("/")[-1]

            result.append({
                "id": album_id,
                "name": self._read_text(key)
            })

        return result

    def add_photo(self, album_id, name, path):
        if not Path(path).is_file():
            raise ValueError(f"Файл {path} не найден")

        self._require_album(album_id)

        photo_id = str(uuid7())

        content_type = (
            mimetypes.guess_type(path)[0]
            or "application/octet-stream"
        )

        self.s3.upload_file(
            str(path),
            self.photos_bucket,
            f"photos/{photo_id}",
            ExtraArgs={"ContentType": content_type}
        )

        self._write_text(
            f"photos/{album_id}/{photo_id}",
            name
        )

        return photo_id

    def list_photos(self, album_id):
        self._require_album(album_id)

        result = []

        for key in self._list_keys(f"photos/{album_id}/"):
            photo_id = key.split("/")[-1]

            result.append({
                "id": photo_id,
                "name": self._read_text(key),
                "url": (
                    f"https://{self.photos_bucket}"
                    f"/photos/{photo_id}"
                )
            })

        return result

    def delete_photo(self, album_id, photo_id):
        self._require_album(album_id)

        key = f"photos/{album_id}/{photo_id}"

        if not self._exists(self.meta_bucket, key):
            raise ValueError(
                f"Фотография {photo_id} не найдена"
            )

        self.s3.delete_object(
            Bucket=self.meta_bucket,
            Key=key
        )

        self.s3.delete_object(
            Bucket=self.photos_bucket,
            Key=f"photos/{photo_id}"
        )

    def delete_album(self, album_id):
        self._require_album(album_id)

        keys = list(
            self._list_keys(f"photos/{album_id}/")
        )

        for key in keys:
            photo_id = key.split("/")[-1]

            self.s3.delete_object(
                Bucket=self.photos_bucket,
                Key=f"photos/{photo_id}"
            )

            self.s3.delete_object(
                Bucket=self.meta_bucket,
                Key=key
            )

        self.s3.delete_object(
            Bucket=self.meta_bucket,
            Key=f"albums/{album_id}"
        )