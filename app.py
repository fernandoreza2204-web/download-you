from flask import Flask, render_template, request, send_file, abort
from yt_dlp import YoutubeDL
from io import BytesIO
import tempfile
import os

app = Flask(__name__)

YDL_OPTS_INFO = {
    "quiet": True,
    "skip_download": True,
    "default_search": "ytsearch10",
    "extract_flat": False,
    "noplaylist": True,
}

def search_youtube(query):
    with YoutubeDL(YDL_OPTS_INFO) as ydl:
        info = ydl.extract_info(query, download=False)
    return info.get("entries", [])[:10]

def stream_download(url, as_audio=False):
    tmp = tempfile.NamedTemporaryFile(delete=False)
    opts = {
        "quiet": True,
        "outtmpl": tmp.name + ".%(ext)s",
        "format": "bestaudio[ext=m4a]/bestaudio/best" if as_audio else "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
    }
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        if as_audio and not filename.endswith(".mp3"):
            # sirve M4A, no convertir
            pass
    tmp_path = filename
    return tmp_path

@app.route("/", methods=["GET", "POST"])
def index():
    videos = []
    if request.method == "POST":
        query = request.form.get("query", "").strip()
        if query:
            videos = search_youtube(query)
    return render_template("index.html", videos=videos)

@app.route("/download")
def download():
    url = request.args.get("url")
    mode = request.args.get("mode", "audio")
    if not url:
        abort(400, "No URL provided")
    try:
        path = stream_download(url, as_audio=(mode == "audio"))
        return send_file(path, as_attachment=True)
    except Exception as e:
        abort(500, f"Download error: {e}")
    finally:
        try: os.remove(path)
        except: pass

if __name__ == "__main__":
    app.run(debug=True,host="0.0.0.0")

