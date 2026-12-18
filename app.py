"""YouTube link -> mp4 file. Run locally: python app.py, then open http://localhost:5000

Setup:
    pip install flask yt-dlp
    install ffmpeg (https://ffmpeg.org) and make sure it's on your PATH

Only use this on videos you own or have permission to download.
"""
import glob
import os
import tempfile

import yt_dlp
from flask import Flask, render_template_string, request, send_file

app = Flask(__name__)

PAGE = """
<!doctype html>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>YouTube to MP4</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 480px; margin: 12vh auto; padding: 0 16px; }
  input, button { width: 100%; padding: 12px; font-size: 16px; margin-top: 10px; box-sizing: border-box; }
  button { background: #111; color: #fff; border: 0; border-radius: 8px; cursor: pointer; }
  .err { color: #b00020; margin-top: 12px; }
</style>
<h2>YouTube to MP4</h2>
<form method="post" onsubmit="this.querySelector('button').textContent='Converting...'">
  <input name="url" placeholder="Paste a YouTube link" required>
  <button>Convert</button>
</form>
{% if error %}<p class="err">{{ error }}</p>{% endif %}
"""


@app.get("/")
def index():
    return render_template_string(PAGE, error=None)


@app.post("/")
def convert():
    url = request.form["url"].strip()
    tmp = tempfile.mkdtemp()
    opts = {
        "format": "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
        "merge_output_format": "mp4",
        "outtmpl": os.path.join(tmp, "%(title).100s.%(ext)s"),
        "noplaylist": True,
        "quiet": True,
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        files = glob.glob(os.path.join(tmp, "*.mp4"))
        if not files:
            raise RuntimeError("No mp4 was produced.")
        return send_file(files[0], as_attachment=True)
    except Exception as e:
        return render_template_string(PAGE, error=f"Couldn't convert that link: {e}"), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
