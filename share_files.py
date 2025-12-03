import http.server
import socketserver
import socket
import os
import sys
import urllib.parse
import html

# Default port
PORT = 8000

def get_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # doesn't even have to be reachable
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # If accessing the root, serve our custom UI
        if self.path == '/':
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            
            # Get list of files in current directory (which is 'public')
            try:
                files = os.listdir(os.getcwd())
            except OSError:
                files = []
            
            # Filter out hidden files
            files = [f for f in files if not f.startswith('.')]
            files.sort()

            # Build HTML
            content = """
            <!DOCTYPE html>
            <html lang="en">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Shared Files</title>
                <style>
                    :root {
                        --bg-color: #0f172a;
                        --card-bg: #1e293b;
                        --text-primary: #f8fafc;
                        --text-secondary: #94a3b8;
                        --accent: #3b82f6;
                        --accent-hover: #2563eb;
                    }
                    body {
                        font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                        background-color: var(--bg-color);
                        color: var(--text-primary);
                        margin: 0;
                        padding: 2rem;
                        display: flex;
                        flex-direction: column;
                        align-items: center;
                        min-height: 100vh;
                    }
                    .container {
                        width: 100%;
                        max-width: 800px;
                    }
                    h1 {
                        text-align: center;
                        margin-bottom: 2rem;
                        font-weight: 300;
                        letter-spacing: 1px;
                    }
                    .file-list {
                        display: grid;
                        gap: 1rem;
                    }
                    .file-card {
                        background-color: var(--card-bg);
                        padding: 1.5rem;
                        border-radius: 12px;
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
                        transition: transform 0.2s;
                    }
                    .file-card:hover {
                        transform: translateY(-2px);
                    }
                    .file-info {
                        display: flex;
                        flex-direction: column;
                        gap: 0.25rem;
                    }
                    .file-name {
                        font-size: 1.1rem;
                        font-weight: 500;
                    }
                    .file-size {
                        font-size: 0.875rem;
                        color: var(--text-secondary);
                    }
                    .download-btn {
                        background-color: var(--accent);
                        color: white;
                        text-decoration: none;
                        padding: 0.5rem 1rem;
                        border-radius: 6px;
                        font-weight: 500;
                        transition: background-color 0.2s;
                        display: flex;
                        align-items: center;
                        gap: 0.5rem;
                    }
                    .download-btn:hover {
                        background-color: var(--accent-hover);
                    }
                    .empty-state {
                        text-align: center;
                        color: var(--text-secondary);
                        margin-top: 3rem;
                        font-style: italic;
                    }
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>Available Files</h1>
                    <div class="file-list">
            """
            
            if not files:
                content += '<div class="empty-state">No files shared yet. Copy files to the "public" folder to see them here.</div>'
            
            for name in files:
                # Get file size
                try:
                    size = os.path.getsize(name)
                    # Format size
                    for unit in ['B', 'KB', 'MB', 'GB']:
                        if size < 1024.0:
                            break
                        size /= 1024.0
                    size_str = f"{size:.1f} {unit}"
                except OSError:
                    size_str = "Unknown size"
                
                # URL encode the filename for the link
                link = urllib.parse.quote(name)
                safe_name = html.escape(name)
                
                content += f"""
                        <div class="file-card">
                            <div class="file-info">
                                <span class="file-name">{safe_name}</span>
                                <span class="file-size">{size_str}</span>
                            </div>
                            <a href="{link}" class="download-btn" download>
                                <span>Download</span>
                                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
                            </a>
                        </div>
                """
            
            content += """
                    </div>
                </div>
            </body>
            </html>
            """
            
            self.wfile.write(content.encode('utf-8'))
        else:
            # For all other requests (file downloads), use the default handler
            super().do_GET()

def run_server(port):
    # Create public directory if it doesn't exist
    public_dir = os.path.join(os.getcwd(), 'public')
    if not os.path.exists(public_dir):
        os.makedirs(public_dir)
        print(f"Created 'public' directory at {public_dir}")

    # Change to the public directory to serve files from there
    os.chdir(public_dir)
    
    # Use our custom handler
    Handler = CustomHandler
    
    # Allow address reuse to avoid "Address already in use" errors on quick restarts
    socketserver.TCPServer.allow_reuse_address = True

    try:
        with socketserver.TCPServer(("", port), Handler) as httpd:
            ip = get_ip()
            print(f"\n{'='*60}")
            print(f" FILE SHARING STARTED")
            print(f"{'='*60}")
            print(f"Sharing files from: {public_dir}")
            print(f"\nTo share a file, copy it into the 'public' folder.")
            print(f"\nTo access them from another PC, open a browser and go to:")
            print(f"\n    http://{ip}:{port}")
            print(f"\n{'='*60}")
            print("Press Ctrl+C to stop sharing.")
            httpd.serve_forever()
    except OSError as e:
        if e.errno == 98 or e.errno == 10048: # Address already in use
            print(f"Port {port} is busy. Trying {port+1}...")
            run_server(port + 1)
        else:
            print(f"Error starting server: {e}")
    except KeyboardInterrupt:
        print("\nStopping server.")
        sys.exit(0)

if __name__ == "__main__":
    run_server(PORT)
