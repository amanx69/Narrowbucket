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


# media_files/tasks.py

@shared_task
def image_compress(media_id):
    from ..models import Media

    try:
        media = Media.objects.get(id=media_id)

      

        img           = Image.open(media.file.path)
        original_size = os.path.getsize(media.file.path)
        

        if img.mode in ("RGBA", "P", "LA"):
            img = img.convert("RGB")

        img.thumbnail((1920, 1080), RESAMPLE)

        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=75, optimize=True)
        buffer.seek(0)

        compressed_size = buffer.getbuffer().nbytes
        saved           = round((1 - compressed_size / original_size) * 100, 1)
    
        name     = os.path.splitext(os.path.basename(media.file.name))[0]
        filename = f"{name}_compressed.jpg"

        media.compress_media.save(               
            filename,
            ContentFile(buffer.read()),
            save = True                        
        )

     

    except Media.DoesNotExist:
            print("file dosenot exit")
    except Exception as e:
        print(f" Image compress error: {e}")




@shared_task
def video_compress(media_id):
    from ..models import Media

    output_path = None

    try:
        media         = Media.objects.get(id=media_id)
        input_path    = media.file.path
        name          = os.path.splitext(os.path.basename(input_path))[0]
        output_path   = f"/tmp/{name}_compressed.mp4"
        original_size = os.path.getsize(input_path)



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
            stdout = subprocess.PIPE,
            stderr = subprocess.PIPE,
        )

        if result.returncode != 0:
        
            return

        compressed_size = os.path.getsize(output_path)
        saved           = round((1 - compressed_size / original_size) * 100, 1)
        print(f"✅ Compressed : {round(compressed_size / (1024 * 1024), 2)} MB")
        print(f"💾 Saved      : {saved}%")

  
        with open(output_path, "rb") as f:
            filename = f"{name}_compressed.mp4"
            media.compress_media.save(            
                filename,
                ContentFile(f.read()),
                save = True                     
            )



    except Media.DoesNotExist:
        print("video donenot exit")

    except Exception as e:
        print(f" Video compress error: {e}")
    finally:
        if output_path and os.path.exists(output_path):
            os.remove(output_path)