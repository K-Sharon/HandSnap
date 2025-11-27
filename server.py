# server.py
from flask import Flask, send_from_directory, abort
import os
import sys

session_id = sys.argv[1]
app = Flask(__name__)
session_folder = os.path.join("sessions", session_id)

@app.route(f"/{session_id}/<path:filename>")
def serve_file(filename):
    if os.path.exists(os.path.join(session_folder, filename)):
        return send_from_directory(session_folder, filename)
    else:
        return abort(404)

@app.route(f"/{session_id}/")
def viewer():
    return send_from_directory(session_folder, "index.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
