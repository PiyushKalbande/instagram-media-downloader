import os
import re
import time
import signal
import shutil
import subprocess
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory

app = Flask(__name__)
app.secret_key = "replace-with-a-secure-secret"

COOKIES_PATH = r"D:\Projects\Python\cookies.txt"
DOWNLOAD_ROOT = os.path.join("static", "downloads")
os.makedirs(DOWNLOAD_ROOT, exist_ok=True)

SAFE_NAME_RE = re.compile(r"[^a-zA-Z0-9._-]+")
current_process = None

def clear_downloads():
    for filename in os.listdir(DOWNLOAD_ROOT):
        file_path = os.path.join(DOWNLOAD_ROOT, filename)
        try:
            if os.path.isfile(file_path) or os.path.islink(file_path):
                os.unlink(file_path)
            elif os.path.isdir(file_path):
                shutil.rmtree(file_path)
        except Exception:
            pass

def safe_name(name: str) -> str:
    return SAFE_NAME_RE.sub("_", name).strip("_") or "unk"

def run_gallery_dl(url: str, dest_dir: str):
    global current_process
    cmd = [
        "gallery-dl",
        "--cookies", COOKIES_PATH,
        "--filename", "{category}_{id}_{num}.{extension}",
        "--range", "1-50",
        "-d", dest_dir,
        url
    ]
    try:
        current_process = subprocess.Popen(
            cmd, 
            stdout=subprocess.PIPE, 
            stderr=subprocess.PIPE, 
            text=True,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == 'nt' else 0
        )
        
        stdout, stderr = current_process.communicate(timeout=300)
        return (current_process.returncode == 0), stdout, stderr
    except subprocess.TimeoutExpired:
        if current_process:
            current_process.kill()
        return False, "", "Timeout"
    except Exception as e:
        return False, "", str(e)
    finally:
        current_process = None

def list_new_files(dest_dir: str, start_ts: float):
    new_files = []

    for root, _, files in os.walk(dest_dir):
        for f in files:
            full_path = os.path.join(root, f)

            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.mp4', '.mov', '.webm', '.m4v')):
                try:
                
                    rel_path = os.path.relpath(full_path, start=DOWNLOAD_ROOT)
                    new_files.append(rel_path.replace("\\", "/"))
                except Exception:
                    continue
    new_files.sort()
    return new_files

@app.route("/cancel-download")
def cancel_download_route():
    global current_process
    if current_process:
        try:
            if os.name == 'nt':
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(current_process.pid)])
            else:
                current_process.terminate()
            
            print(f"Process {current_process.pid} terminated by user.")
        except Exception as e:
            print(f"Error killing process: {e}")
        finally:
            current_process = None

    clear_downloads()
    flash("Download was cancelled and cleared.", "warning")
    return redirect(url_for("index"))


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        url = (request.form.get("url") or "").strip()
        confirmed = (request.form.get("confirmed") == "true")

        if not url:
            flash("Please enter a URL", "error")
            return redirect(url_for("index"))

        is_mass_download = not any(x in url for x in ['/p/', '/reels/', '/reel/', '/stories/'])

        if is_mass_download and not confirmed:
            return render_template("warning.html", url=url)

        clear_downloads()

        stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
        dest_dir = os.path.join(DOWNLOAD_ROOT, safe_name(stamp))
        os.makedirs(dest_dir, exist_ok=True)

        start_ts = time.time()
        
        success, stdout, stderr = run_gallery_dl(url, dest_dir)
        
        files = list_new_files(dest_dir, start_ts)

        if not files:
            if os.path.exists(dest_dir):
                shutil.rmtree(dest_dir, ignore_errors=True)
            flash("No media found or download failed.", "error")
            return redirect(url_for("index"))

        return render_template("results.html", url=url, success=True, files=files, count=len(files))

    return render_template("index.html")

@app.route("/downloads/<path:filename>")
def serve_download(filename):
    return send_from_directory(DOWNLOAD_ROOT, filename, as_attachment=False)

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
