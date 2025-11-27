
import cv2
import mediapipe as mp
import pyautogui
import os
from datetime import datetime
from uuid import uuid4
import subprocess
import qrcode
import time
import shutil
import requests
import tkinter as tk
from tkinter import ttk
import threading
import win32clipboard

# Clean old sessions and QR codes
for folder in ["sessions", "qrcodes"]:
    if os.path.exists(folder):
        shutil.rmtree(folder)
    os.makedirs(folder)
# === Generate session ID ===
session_id = uuid4().hex[:8]
session_folder = os.path.join("sessions", session_id)
os.makedirs(session_folder, exist_ok=True)
received_folder = os.path.join(session_folder, "received")
os.makedirs(received_folder, exist_ok=True)

# === Start Flask server in background ===
subprocess.Popen(["python", "server.py", session_id])
time.sleep(2)  # Give Flask a moment to start

# === Start Ngrok tunnel ===
subprocess.Popen(["ngrok", "http", "--inspect=false", "5000"])
time.sleep(3)  # Give Ngrok time to initialize

# === Get public URL from Ngrok API ===
try:
    ngrok_api = "http://localhost:4040/api/tunnels"
    response = requests.get(ngrok_api).json()
    public_url = response['tunnels'][0]['public_url']
    url = f"{public_url}/{session_id}"
    print(f"[Ngrok URL] {url}")

    # Generate and save QR code
    os.makedirs("qrcodes", exist_ok=True)
    qr = qrcode.make(url)
    qr_path = os.path.join("qrcodes", f"qr_{session_id}.png")
    qr.save(qr_path)

    try:
        from PIL import Image
        Image.open(qr_path).show()
    except:
        print(f"[QR Code Saved] Open manually: {qr_path}")
except Exception as e:
    print("[ERROR] Failed to get Ngrok URL.", e)
    url = None

# === POP-UP feature ===
def show_popup(message="Saved!", duration=500):
    def popup():
        root = tk.Tk()
        root.overrideredirect(True)
        root.attributes('-topmost', True)
        root.geometry("150x50+20+20")
        root.configure(bg="#007BFF")

        label = tk.Label(root, text=message, bg="#00FF04", fg="white", font=("Segoe UI", 11, "bold"))
        label.pack(expand=True, fill='both')

        root.after(duration, root.destroy)
        root.mainloop()

    threading.Thread(target=popup).start()


# === Update HTML Viewer ===
def update_html():
    screenshots = sorted([f for f in os.listdir(session_folder) if f.endswith(".png")], reverse=True)
    files = sorted([f for f in os.listdir(received_folder)], reverse=True)

    latest_img = screenshots[0] if screenshots else None
    older_imgs = screenshots[1:]

    latest_file = files[0] if files else None
    older_files = files[1:]

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>File Transfer Hub</title>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            body {{
                font-family: 'Segoe UI', Arial, sans-serif;
                margin: 0;
                padding: 20px;
                background: #f5f7fa;
                color: #333;
                min-height: 100vh;
            }}
            h1 {{
                text-align: center;
                margin: 20px 0 30px;
                color: #007BFF;
                font-weight: 600;
                font-size: 2.2rem;
                position: relative;
                padding-bottom: 10px;
            }}
            h1::after {{
                content: '';
                position: absolute;
                bottom: 0;
                left: 50%;
                transform: translateX(-50%);
                width: 80px;
                height: 4px;
                background: #007BFF;
                border-radius: 2px;
            }}
            .container {{
                display: flex;
                justify-content: center;
                align-items: center;
                margin: 20px auto;
                max-width: 1200px;
                flex-wrap: wrap;
                gap: 20px;
            }}
            .card {{
                background: white;
                border-radius: 12px;
                padding: 20px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                text-align: center;
                transition: all 0.3s ease;
                border: 1px solid rgba(0, 0, 0, 0.05);
                width: 300px;
            }}
            .card img {{
                max-width: 100%;
                height: auto;
                border-radius: 8px;
                display: block;
                margin: 0 auto 15px;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
            }}
            .card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 10px 20px rgba(0, 0, 0, 0.15);
            }}
            .file-name {{
                font-weight: 500;
                margin-bottom: 15px;
                word-break: break-word;
            }}
            .download-btn {{
                display: inline-block;
                padding: 10px 25px;
                background: #007BFF;
                color: white;
                text-decoration: none;
                border-radius: 6px;
                font-weight: 500;
                transition: all 0.3s ease;
                box-shadow: 0 3px 6px rgba(0, 0, 0, 0.1);
            }}
            .download-btn:hover {{
                background: #0069d9;
                transform: translateY(-2px);
                box-shadow: 0 5px 10px rgba(0, 0, 0, 0.2);
            }}
            .toggle-btn {{
                display: block;
                margin: 30px auto;
                padding: 12px 30px;
                background: #007BFF;
                color: white;
                text-align: center;
                border-radius: 30px;
                cursor: pointer;
                font-weight: 500;
                font-size: 1rem;
                border: none;
                transition: all 0.3s ease;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }}
            .toggle-btn:hover {{
                background: #0069d9;
                transform: translateY(-3px);
                box-shadow: 0 8px 15px rgba(0, 0, 0, 0.2);
            }}
            #olderScreenshots, #olderFiles {{
                display: none;
                animation: fadeIn 0.5s ease;
                width: 100%;
            }}
            .empty-message {{
                text-align: center;
                color: #666;
                font-style: italic;
                width: 100%;
            }}
            @keyframes fadeIn {{
                from {{ opacity: 0; transform: translateY(20px); }}
                to {{ opacity: 1; transform: translateY(0); }}
            }}
        </style>
        <script>
            function toggleSection(sectionId, buttonId) {{
                var section = document.getElementById(sectionId);
                var btn = document.getElementById(buttonId);
                if (section.style.display === 'none') {{
                    section.style.display = 'flex';
                    btn.innerText = 'Show Less';
                }} else {{
                    section.style.display = 'none';
                    btn.innerText = 'Show More';
                }}
            }}
        </script>
    </head>
    <body>
        <!-- Screenshots Section -->
        <h1>Your Latest Screenshot</h1>
        <div class="container">
            {f'''
            <div class="card">
                <img src="{latest_img}" alt="Latest Screenshot">
                <a href="{latest_img}" download class="download-btn">Download</a>
            </div>
            ''' if latest_img else '<p class="empty-message">No screenshots yet.</p>'}
        </div>

        {"<button class='toggle-btn' id='toggleScreenshotsBtn' onclick='toggleSection(\"olderScreenshots\", \"toggleScreenshotsBtn\")'>Show More</button>" if older_imgs else ""}

        <div id="olderScreenshots" class="container">
            {"".join(
                f'<div class="card">'
                f'<img src="{img}" alt="Screenshot">'
                f'<a href="{img}" download class="download-btn">Download</a>'
                f'</div>'
                for img in older_imgs
            )}
        </div>

        <!-- Files Section -->
        <h1>Latest Shared File</h1>
        <div class="container">
            {f'''
            <div class="card">
                <p class="file-name">{latest_file}</p>
                <a href="received/{latest_file}" download class="download-btn">Download</a>
            </div>
            ''' if latest_file else '<p class="empty-message">No files shared yet.</p>'}
        </div>

        {"<button class='toggle-btn' id='toggleFilesBtn' onclick='toggleSection(\"olderFiles\", \"toggleFilesBtn\")'>Show More</button>" if older_files else ""}

        <div id="olderFiles" class="container">
            {"".join(
                f'<div class="card">'
                f'<p class="file-name">{f}</p>'
                f'<a href="received/{f}" download class="download-btn">Download</a>'
                f'</div>'
                for f in older_files
            )}
        </div>
    </body>
    </html>"""
    
    with open(os.path.join(session_folder, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_content)



# === File transfer progress UI ===
class UploadProgressBar:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("File Transfer Progress")
        self.root.geometry("400x150")
        self.root.attributes('-topmost', True)
        self.progress = ttk.Progressbar(self.root, orient="horizontal", length=300, mode="determinate")
        self.progress.pack(pady=20)
        self.status_label = tk.Label(self.root, text="Ready to transfer")
        self.status_label.pack()
        self.file_label = tk.Label(self.root, text="")
        self.file_label.pack()
        self.percent_label = tk.Label(self.root, text="0%")
        self.percent_label.pack()
        self.root.withdraw()

    def show(self, filename):
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        self.file_label.config(text=f"File: {os.path.basename(filename)}")
        self.progress["value"] = 0
        self.percent_label.config(text="0%")
        self.status_label.config(text="Transferring...")
        self.root.update()

    def update(self, percentage):
        self.progress["value"] = percentage
        self.percent_label.config(text=f"{percentage}%")
        self.root.update()

    def complete(self):
        self.status_label.config(text="Transfer complete!")
        self.progress["value"] = 100
        self.percent_label.config(text="100%")
        self.root.update()
        time.sleep(0.5)
        self.root.withdraw()

# === Gesture File Transfer Handler ===
class GestureFileTransfer:
    def __init__(self):
        self.progress_ui = UploadProgressBar()
        self.hand_detected = False
        threading.Thread(target=self.progress_ui.root.mainloop, daemon=True).start()

    def copy_file_with_progress(self, src_path):
        filename = os.path.basename(src_path)
        dest_path = os.path.join(received_folder, filename)
        self.progress_ui.show(src_path)
        total_size = os.path.getsize(src_path)
        copied = 0
        chunk_size = 1024 * 1024
        with open(src_path, 'rb') as src, open(dest_path, 'wb') as dst:
            while True:
                chunk = src.read(chunk_size)
                if not chunk:
                    break
                dst.write(chunk)
                copied += len(chunk)
                progress = int((copied / total_size) * 100)
                self.progress_ui.update(progress)
        self.progress_ui.complete()
        update_html()

    def get_clipboard_file(self):
        try:
            win32clipboard.OpenClipboard()
            if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_HDROP):
                files = win32clipboard.GetClipboardData(win32clipboard.CF_HDROP)
                if files and os.path.exists(files[0]):
                    return files[0]
        finally:
            win32clipboard.CloseClipboard()
        return None

# === Main Gesture Loop ===
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
cap = cv2.VideoCapture(0)
fist_closed = False
file_transfer = GestureFileTransfer()

while cap.isOpened():
    success, image = cap.read()
    if not success:
        continue

    image = cv2.flip(image, 1)
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        hand = results.multi_hand_landmarks[0]
        lm = hand.landmark

        # === Screenshot (fist) ===
        if lm[4].y > lm[8].y:  # thumb over index = fist
            if not fist_closed:
                fist_closed = True
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{ts}.png"
                path = os.path.join(session_folder, filename)
                pyautogui.screenshot().save(path)
                print(f"[Saved] {filename}")
                update_html()
                show_popup("Screenshot Sent!", duration=700)
        else:
            fist_closed = False

        # === File Send (☝️ index only) ===
        is_pointing = (
            lm[8].y < lm[6].y and
            lm[12].y > lm[10].y and
            lm[16].y > lm[14].y and
            lm[20].y > lm[18].y
        )
        if is_pointing and not file_transfer.hand_detected:
            file_transfer.hand_detected = True
            file_path = file_transfer.get_clipboard_file()
            if file_path:
                file_transfer.copy_file_with_progress(file_path)
        elif not is_pointing:
            file_transfer.hand_detected = False

    cv2.imshow("Gesture Control", image)
    if cv2.waitKey(5) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
