#!/usr/bin/env python3
"""
CYBER-DITHER Local Audio & Visualizer Server
Provides:
- Static asset serving with proper MIME types
- HTTP 206 Partial Content (Range requests) for audio streaming
- REST API: /api/tracks (lists available audio files)
- Auto-generation of demo tracks if missing
"""

import http.server
import json
import mimetypes
import os
import re
import socketserver
import subprocess
import sys
import urllib.parse

PORT = 8080
DIRECTORY = os.path.dirname(os.path.abspath(__file__))

# Ensure MIME types are properly registered
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("audio/wav", ".wav")
mimetypes.add_type("audio/mpeg", ".mp3")
mimetypes.add_type("audio/ogg", ".ogg")
mimetypes.add_type("image/svg+xml", ".svg")

def ensure_audio_samples():
    audio_dir = os.path.join(DIRECTORY, "audio")
    track1 = os.path.join(audio_dir, "cyber_overdrive_140bpm.wav")
    track2 = os.path.join(audio_dir, "neon_rain_ambient.wav")
    if not os.path.exists(track1) or not os.path.exists(track2):
        print("[*] Generating procedural demo audio tracks...")
        gen_script = os.path.join(DIRECTORY, "generate_samples.py")
        if os.path.exists(gen_script):
            subprocess.run([sys.executable, gen_script], cwd=DIRECTORY)

class CyberHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def end_headers(self):
        # Enable CORS and disable aggressive caching for development
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Range, Content-Type")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # API: List tracks
        if path == "/api/tracks":
            self.send_tracks_list()
            return

        # Default route to index.html
        if path == "/" or path == "":
            self.path = "/index.html"

        # Handle range requests for audio files
        local_path = self.translate_path(self.path)
        if os.path.isfile(local_path) and "Range" in self.headers:
            self.handle_range_request(local_path)
            return

        super().do_GET()

    def send_tracks_list(self):
        audio_dir = os.path.join(DIRECTORY, "audio")
        tracks = []
        if os.path.exists(audio_dir):
            for fname in sorted(os.listdir(audio_dir)):
                if fname.lower().endswith((".wav", ".mp3", ".ogg", ".flac", ".m4a")):
                    title = os.path.splitext(fname)[0].replace("_", " ").title()
                    # Classify vibe based on name
                    is_energetic = "overdrive" in fname.lower() or "140bpm" in fname.lower() or "cyber" in fname.lower()
                    tracks.append({
                        "filename": fname,
                        "title": title,
                        "url": f"/audio/{fname}",
                        "isDemo": fname in ["cyber_overdrive_140bpm.wav", "neon_rain_ambient.wav"],
                        "vibe": "energetic" if is_energetic else "mellow"
                    })
        payload = json.dumps({"tracks": tracks}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def handle_range_request(self, file_path):
        range_header = self.headers.get("Range")
        match = re.match(r"bytes=(\d+)-(\d*)", range_header)
        if not match:
            super().do_GET()
            return

        file_size = os.path.getsize(file_path)
        start = int(match.group(1))
        end = int(match.group(2)) if match.group(2) else file_size - 1

        if start >= file_size:
            self.send_error(416, "Requested Range Not Satisfiable")
            return

        end = min(end, file_size - 1)
        length = end - start + 1

        mime_type, _ = mimetypes.guess_type(file_path)
        if not mime_type:
            mime_type = "application/octet-stream"

        self.send_response(206)
        self.send_header("Content-Type", mime_type)
        self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
        self.send_header("Content-Length", str(length))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()

        with open(file_path, "rb") as f:
            f.seek(start)
            bytes_to_send = length
            chunk_size = 64 * 1024
            while bytes_to_send > 0:
                chunk = f.read(min(bytes_to_send, chunk_size))
                if not chunk:
                    break
                self.wfile.write(chunk)
                bytes_to_send -= len(chunk)

def run(port=PORT):
    ensure_audio_samples()
    
    # Try preferred port, otherwise increment if occupied
    attempts = 0
    actual_port = port
    httpd = None
    while attempts < 10:
        try:
            # Allow port reuse immediately
            socketserver.TCPServer.allow_reuse_address = True
            httpd = socketserver.TCPServer(("", actual_port), CyberHandler)
            break
        except OSError:
            actual_port += 1
            attempts += 1

    if not httpd:
        print(f"[!] Could not bind to port {port} or next 10 ports.")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  CYBER-DITHER 3D MUSIC VISUALIZER SERVER")
    print("=" * 60)
    print(f"  > Local URL:     http://localhost:{actual_port}")
    print(f"  > Network URL:   http://127.0.0.1:{actual_port}")
    print(f"  > Root Directory: {DIRECTORY}")
    print(f"  > Press Ctrl+C to stop the server")
    print("=" * 60 + "\n")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Server stopping...")
        httpd.server_close()
        sys.exit(0)

if __name__ == "__main__":
    p = PORT
    if len(sys.argv) > 1:
        try:
            p = int(sys.argv[1].replace("--port=", "").replace("-p", ""))
        except ValueError:
            pass
    run(p)
