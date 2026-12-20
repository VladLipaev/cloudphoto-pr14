#!/usr/bin/env python3

import argparse
import sys

from storage import CloudPhotoStorage


def main():
    parser = argparse.ArgumentParser(
        description="Управление альбомами и фотографиями"
    )

    commands = parser.add_mutually_exclusive_group(
        required=True
    )

    commands.add_argument("--add-album", metavar="NAME")

    commands.add_argument(
        "--list-albums",
        action="store_true"
    )

    commands.add_argument(
        "--add-photo",
        nargs=3,
        metavar=("ALBUM_ID", "NAME", "PATH")
    )

    commands.add_argument(
        "--list-photos",
        metavar="ALBUM_ID"
    )

    commands.add_argument(
        "--delete-photo",
        nargs=2,
        metavar=("ALBUM_ID", "PHOTO_ID")
    )

    commands.add_argument(
        "--delete-album",
        metavar="ALBUM_ID"
    )

    args = parser.parse_args()

    try:
        storage = CloudPhotoStorage()

        if args.add_album is not None:
            storage.add_album(args.add_album)

        elif args.list_albums:
            for album in storage.list_albums():
                print(
                    album["id"],
                    album["name"],
                    sep="\t"
                )

        elif args.add_photo:
            storage.add_photo(*args.add_photo)

        elif args.list_photos is not None:
            for photo in storage.list_photos(args.list_photos):
                print(
                    photo["id"],
                    photo["name"],
                    photo["url"],
                    sep="\t"
                )

        elif args.delete_photo:
            storage.delete_photo(*args.delete_photo)

        elif args.delete_album is not None:
            storage.delete_album(args.delete_album)

        return 0

    except Exception as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())