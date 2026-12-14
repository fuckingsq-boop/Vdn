from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
import yt_dlp
import os
import uuid

app = FastAPI()
DOWNLOAD_DIR = "downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

@app.get("/", response_class=HTMLResponse)
def home():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/download")
def download_video(url: str):
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="URL tidak valid")

    file_id = str(uuid.uuid4())
    output_template = os.path.join(DOWNLOAD_DIR, f"{file_id}.%(ext)s")

    ydl_opts = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl": output_template,
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            title = "".join(c for c in info.get("title", "video") if c.isalnum() or c in " -_").strip()

        final_file = os.path.join(DOWNLOAD_DIR, f"{file_id}.mp4")
        if not os.path.exists(final_file):
            raise HTTPException(status_code=500, detail="Gagal memproses file MP4")

        return FileResponse(
            path=final_file,
            media_type="video/mp4",
            filename=f"{title or 'video'}.mp4"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Gagal mengunduh: {str(e)}")
