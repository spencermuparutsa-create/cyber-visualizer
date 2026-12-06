#!/usr/bin/env python3
"""
Unit test for CyberHandler logic, API endpoints, and Range requests.
"""

import io
import json
import os
import sys
import unittest
from server import CyberHandler, ensure_audio_samples

class MockSocket:
    def __init__(self, data):
        self.rfile = io.BytesIO(data)
        self.wfile = io.BytesIO()

    def makefile(self, mode, *args, **kwargs):
        if "r" in mode:
            return self.rfile
        return self.wfile

    def sendall(self, data):
        self.wfile.write(data)


class TestCyberServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ensure_audio_samples()

    def test_api_tracks(self):
        req = b"GET /api/tracks HTTP/1.1\r\nHost: localhost\r\n\r\n"
        sock = MockSocket(req)
        # Instantiate handler with mock
        handler = CyberHandler(sock, ("127.0.0.1", 12345), None)
        response_data = sock.wfile.getvalue()
        
        self.assertIn(b"HTTP/1.0 200 OK", response_data)
        self.assertIn(b"Content-Type: application/json", response_data)
        
        # Parse body
        body = response_data.split(b"\r\n\r\n", 1)[1]
        data = json.loads(body.decode("utf-8"))
        self.assertIn("tracks", data)
        self.assertTrue(len(data["tracks"]) >= 2)
        filenames = [t["filename"] for t in data["tracks"]]
        self.assertIn("cyber_overdrive_140bpm.wav", filenames)
        self.assertIn("neon_rain_ambient.wav", filenames)
        print("[OK] test_api_tracks passed. Found tracks:", filenames)

    def test_range_request(self):
        req = b"GET /audio/cyber_overdrive_140bpm.wav HTTP/1.1\r\nHost: localhost\r\nRange: bytes=0-49\r\n\r\n"
        sock = MockSocket(req)
        handler = CyberHandler(sock, ("127.0.0.1", 12345), None)
        response_data = sock.wfile.getvalue()

        self.assertIn(b"HTTP/1.0 206 Partial Content", response_data)
        self.assertIn(b"Content-Range: bytes 0-49/", response_data)
        self.assertIn(b"Content-Length: 50", response_data)
        
        body = response_data.split(b"\r\n\r\n", 1)[1]
        self.assertEqual(len(body), 50)
        self.assertTrue(body.startswith(b"RIFF"))
        print("[OK] test_range_request passed. Received 50 bytes with RIFF header.")

    def test_index_html_served(self):
        req = b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n"
        sock = MockSocket(req)
        handler = CyberHandler(sock, ("127.0.0.1", 12345), None)
        response_data = sock.wfile.getvalue()

        self.assertIn(b"HTTP/1.0 200 OK", response_data)
        self.assertIn(b"CYBER-DITHER", response_data)
        print("[OK] test_index_html_served passed.")

if __name__ == "__main__":
    unittest.main()
