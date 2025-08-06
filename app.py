from flask import Flask, request, render_template, send_file, redirect, url_for, session
from PyPDF2 import PdfMerger
import os
import uuid
import time
from threading import Thread

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Required for session handling

# Base directories
BASE_UPLOAD_FOLDER = "C:\\Users\\Aditya\\Desktop\\PDFMerger\\venv\\uploads"
BASE_MERGED_FOLDER = "C:\\Users\\Aditya\\Desktop\\PDFMerger\\venv\\merged_outputs"
os.makedirs(BASE_UPLOAD_FOLDER, exist_ok=True)
os.makedirs(BASE_MERGED_FOLDER, exist_ok=True)

def get_user_upload_folder():
    """Get or create user-specific upload folder"""
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
    
    user_folder = os.path.join(BASE_UPLOAD_FOLDER, session['user_id'])
    os.makedirs(user_folder, exist_ok=True)
    return user_folder

def get_user_merged_folder():
    """Get or create user-specific merged output folder"""
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())
    
    merged_folder = os.path.join(BASE_MERGED_FOLDER, session['user_id'])
    os.makedirs(merged_folder, exist_ok=True)
    return merged_folder

def get_user_merged_path():
    """Get user-specific merged file path"""
    return os.path.join(get_user_merged_folder(), "merged.pdf")

def cleanup_old_files():
    """Background task to delete files older than 1 hour"""
    while True:
        try:
            now = time.time()
            # Clean uploads folder
            for user_folder in os.listdir(BASE_UPLOAD_FOLDER):
                folder_path = os.path.join(BASE_UPLOAD_FOLDER, user_folder)
                if os.path.isdir(folder_path) and (now - os.path.getmtime(folder_path) > 3600):
                    for filename in os.listdir(folder_path):
                        os.remove(os.path.join(folder_path, filename))
                    os.rmdir(folder_path)
            
            # Clean merged outputs folder
            for user_folder in os.listdir(BASE_MERGED_FOLDER):
                folder_path = os.path.join(BASE_MERGED_FOLDER, user_folder)
                if os.path.isdir(folder_path) and (now - os.path.getmtime(folder_path) > 3600):
                    for filename in os.listdir(folder_path):
                        os.remove(os.path.join(folder_path, filename))
                    os.rmdir(folder_path)
        except Exception as e:
            print(f"Cleanup error: {e}")
        
        time.sleep(3600)  # Run hourly

# Start cleanup thread
cleanup_thread = Thread(target=cleanup_old_files, daemon=True)
cleanup_thread.start()

@app.route("/")
def index():
    user_folder = get_user_upload_folder()
    files = os.listdir(user_folder)
    return render_template("index.html", files=files)

@app.route("/upload", methods=["POST"])
def upload():
    user_folder = get_user_upload_folder()
    file = request.files["pdf"]
    if file and file.filename.endswith(".pdf"):
        file.save(os.path.join(user_folder, file.filename))
    return redirect(url_for("index"))

@app.route("/merge", methods=["POST"])
def merge():
    user_upload_folder = get_user_upload_folder()
    merged_path = get_user_merged_path()
    
    merger = PdfMerger()
    for filename in os.listdir(user_upload_folder):
        if filename.endswith(".pdf"):
            merger.append(os.path.join(user_upload_folder, filename))
    
    merger.write(merged_path)
    merger.close()

    return f"""
        <h2>Preview Merged PDF</h2>
        <div style="text-align:center;">
            <embed src="/preview" width="80%" height="600px" type="application/pdf"><br><br>
            <a href="/download"><button>Download Merged PDF</button></a>
        </div>
    """

@app.route("/preview")
def preview():
    return send_file(get_user_merged_path())

@app.route("/download")
def download():
    return send_file(
        get_user_merged_path(),
        as_attachment=True,
        download_name="merged.pdf"
    )

@app.route("/preview-single/<filename>")
def preview_single(filename):
    file_path = os.path.join(get_user_upload_folder(), filename)
    if os.path.exists(file_path):
        return send_file(file_path)
    return "File not found", 404

@app.route("/delete-file/<filename>", methods=["POST"])
def delete_file(filename):
    file_path = os.path.join(get_user_upload_folder(), filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    return redirect(url_for("index"))

@app.route("/clear-all", methods=["POST"])
def clear_all():
    user_folder = get_user_upload_folder()
    for filename in os.listdir(user_folder):
        file_path = os.path.join(user_folder, filename)
        try:
            os.remove(file_path)
        except:
            pass
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)