#!/usr/bin/env python3
"""
Simple HTTP server for serving the frontend files
"""
import http.server
import socketserver
import os
import sys
from pathlib import Path

# Get the directory where this script is located
script_dir = Path(__file__).parent
os.chdir(script_dir)

PORT = 3000

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Add CORS headers
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

if __name__ == "__main__":
    try:
        with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
            print(f"Frontend server running at http://localhost:{PORT}")
            print(f"Serving files from: {script_dir}")
            print("Press Ctrl+C to stop the server")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"Port {PORT} is already in use. Please stop the other server or use a different port.")
        else:
            print(f"Error starting server: {e}")
        sys.exit(1) 