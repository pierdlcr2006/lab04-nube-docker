import os
import shutil
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from flask import Flask, flash, redirect, render_template, request, send_file, url_for
from yt_dlp import YoutubeDL

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "change-me-in-production")

SUPPORTED_DOMAINS = {
    "youtube": ("youtube.com", "youtu.be"),
    "instagram": ("instagram.com",),
    "tiktok": ("tiktok.com",),
    "facebook": ("facebook.com", "fb.watch"),
    "linkedin": ("linkedin.com",),
}


def _extract_domain(url: str) -> str:
    parsed = urlparse(url)
    return parsed.netloc.lower().replace("www.", "")


def _validate_platform(url: str, platform: str) -> bool:
    if platform == "auto":
        return True

    domain = _extract_domain(url)
    allowed_domains = SUPPORTED_DOMAINS.get(platform, ())
    return any(domain.endswith(allowed) for allowed in allowed_domains)


def _download_video(url: str, output_dir: str) -> Path:
    ydl_opts = {
        "format": "bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "noplaylist": True,
        "outtmpl": str(Path(output_dir) / "%(title).80s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
    }

    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        file_path = ydl.prepare_filename(info)

    candidate = Path(file_path)
    if candidate.exists():
        return candidate

    files = sorted(Path(output_dir).glob("*"), key=lambda p: p.stat().st_mtime, reverse=True)
    for file_item in files:
        if file_item.is_file() and not file_item.name.endswith(".part"):
            return file_item

    raise FileNotFoundError("No se pudo localizar el archivo descargado.")


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/download", methods=["POST"])
def download():
    url = request.form.get("url", "").strip()
    platform = request.form.get("platform", "auto").strip().lower()

    if not url:
        flash("Debes ingresar una URL.", "error")
        return redirect(url_for("index"))

    if not _validate_platform(url, platform):
        flash("La URL no coincide con la plataforma seleccionada.", "error")
        return redirect(url_for("index"))

    temp_dir = tempfile.mkdtemp(prefix="video-download-")

    try:
        video_path = _download_video(url, temp_dir)

        response = send_file(
            video_path,
            as_attachment=True,
            download_name=video_path.name,
            mimetype="application/octet-stream",
        )

        @response.call_on_close
        def cleanup_temp_files() -> None:
            shutil.rmtree(temp_dir, ignore_errors=True)

        return response
    except Exception as exc:
        shutil.rmtree(temp_dir, ignore_errors=True)
        flash(f"Error al descargar el video: {exc}", "error")
        return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
