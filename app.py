"""
Interactive Web Dashboard Server for Sound Field Reconstruction & Exposure Estimation.
Serves a modern web UI at http://localhost:8050 with live execution controls.
Uses standard Python library (no Flask/Django installation needed).
"""

import http.server
import socketserver
import json
import urllib.parse
import os
import subprocess
import sys

PORT = 8050
WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=WORKSPACE_DIR, **kwargs)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/" or parsed.path == "/dashboard":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            dashboard_file = os.path.join(WORKSPACE_DIR, "dashboard", "index.html")
            if os.path.exists(dashboard_file):
                with open(dashboard_file, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.wfile.write(b"<h1>Dashboard file not found</h1>")
            return
            
        elif parsed.path == "/api/metrics":
            summary_path = os.path.join(WORKSPACE_DIR, "results", "experiment_summary.json")
            if os.path.exists(summary_path):
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                with open(summary_path, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
            return

        elif parsed.path.startswith("/results/"):
            # Serve SVG and results
            return super().do_GET()

        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/run_pipeline":
            # Execute pipeline
            try:
                content_len = int(self.headers.get('Content-Length', 0))
                post_body = self.rfile.read(content_len).decode('utf-8') if content_len > 0 else "{}"
                params = json.loads(post_body) if post_body else {}
                
                # Execute run_project.py in subprocess
                cmd = [sys.executable, os.path.join(WORKSPACE_DIR, "run_project.py")]
                proc = subprocess.run(cmd, cwd=WORKSPACE_DIR, capture_output=True, text=True)
                
                summary_path = os.path.join(WORKSPACE_DIR, "results", "experiment_summary.json")
                summary_data = {}
                if os.path.exists(summary_path):
                    with open(summary_path, "r") as f:
                        summary_data = json.load(f)
                        
                response_data = {
                    "status": "success" if proc.returncode == 0 else "error",
                    "stdout": proc.stdout,
                    "stderr": proc.stderr,
                    "metrics": summary_data
                }
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps(response_data).encode('utf-8'))
            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "message": str(e)}).encode('utf-8'))
            return
            
        self.send_response(404)
        self.end_headers()

def run_server(port=PORT):
    # Allow address reuse
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", port), DashboardHandler) as httpd:
        print(f"===============================================================")
        print(f"  Sound Field Mapping & dB Exposure Dashboard Live!")
        print(f"  URL: http://localhost:{port}")
        print(f"  Author: Mythrayee | PBL-II Project Review-2")
        print(f"===============================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")

if __name__ == "__main__":
    p = int(sys.argv[1]) if len(sys.argv) > 1 else PORT
    run_server(p)
