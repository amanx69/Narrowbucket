import os
import subprocess
from io import BytesIO
from celery import shared_task
from PIL import Image
from django.core.files.base import ContentFile

try:
    RESAMPLE = Image.Resampling.LANCZOS
except AttributeError:
    RESAMPLE = Image.ANTIALIAS


@shared_task
def image_compress(media_uuid):
    from ..models import Media

    try:
        media = Media.objects.get(uuid=media_uuid)
        print(media)

        media.file.open()
        file_bytes = media.file.read()
        media.file.close()

        original_size = len(file_bytes)

        img = Image.open(BytesIO(file_bytes))

        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")

        img.thumbnail((1920, 1080), RESAMPLE)

        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=75, optimize=True)
        buffer.seek(0)

        compressed_size = buffer.getbuffer().nbytes
        saved = round((1 - compressed_size / original_size) * 100, 1)
        print(f"Saved: {saved}%")

        name = os.path.splitext(os.path.basename(media.file.name))[0]
        filename = f"{name}_compressed.jpg"

        media.compress_media.save(
            filename,
            ContentFile(buffer.read()),
            save=True
        )
    except Media.DoesNotExist:
        print("file does not exist")
    except Exception as e:
        print(f" Image compress error: {e}")


@shared_task
def video_compress(media_uuid):
    from ..models import Media

    output_path = None
    input_path = None

    try:
        media = Media.objects.get(uuid=media_uuid)
        media.file.open()
        file_bytes = media.file.read()
        media.file.close()

        original_size = len(file_bytes)
        print(f"Original size: {round(original_size / (1024 * 1024), 2)} MB")

        name = os.path.splitext(os.path.basename(media.file.name))[0]

        input_path = f"/tmp/{name}_input.mp4"
        output_path = f"/tmp/{name}_compressed.mp4"

        with open(input_path, "wb") as f:
            f.write(file_bytes)

        command = [
            "ffmpeg",
            "-i",      input_path,
            "-vcodec", "libx264",
            "-acodec", "aac",
            "-b:v",    "500k",
            "-s",      "1280x720",
            "-preset", "fast",
            "-y",      output_path,
        ]

        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

        if result.returncode != 0:
            print(f"FFmpeg error: {result.stderr.decode()}")
            return

        compressed_size = os.path.getsize(output_path)
        print(f"Compressed: {round(compressed_size / (1024 * 1024), 2)} MB")

        with open(output_path, "rb") as f:
            filename = f"{name}_compressed.mp4"
            media.compress_media.save(
                filename,
                ContentFile(f.read()),
                save=True
            )
    except Media.DoesNotExist:
        print("video does not exist")
    except Exception as e:
        print(f" Video compress error: {e}")
    finally:
        # Dono temp files cleanup karo
        if input_path and os.path.exists(input_path):
            os.remove(input_path)
        if output_path and os.path.exists(output_path):
            os.remove(output_path)