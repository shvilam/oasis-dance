"""Oasis Dance - local server.

Serves this folder on http://127.0.0.1:8765, opens the page in your browser,
and saves the page's run log to ./logs/ (used for tuning and debugging).

Usage:
    python3 server.py              # port 8765, opens the browser
    python3 server.py 8800         # another port
    python3 server.py --no-open    # don't open the browser
Stop with Ctrl+C.
"""
import http.server
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOGS = ROOT / "logs"
SESSION = LOGS / time.strftime("session-%Y%m%d-%H%M%S.jsonl")
LATEST = LOGS / "latest.jsonl"
MAX_BODY = 2_000_000          # bytes per log POST
MAX_SESSION = 50_000_000      # stop logging a session after ~50 MB


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def log_message(self, *args):  # keep the terminal quiet
        pass

    def end_headers(self):
        # always serve the newest page/tuning (no stale browser cache)
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        if self.path != "/log":
            self.send_error(404)
            return
        try:
            n = int(self.headers.get("Content-Length", 0))
        except ValueError:
            self.send_error(400)
            return
        if n > MAX_BODY:
            self.send_error(413)
            return
        body = self.rfile.read(n).decode("utf-8", "replace")
        lines = [line for line in body.splitlines() if line.strip()]
        if SESSION.exists() and SESSION.stat().st_size > MAX_SESSION:
            lines = []
        for f in (SESSION, LATEST):
            with open(f, "a", encoding="utf-8") as out:
                for line in lines:
                    out.write(line + "\n")
        self.send_response(204)
        self.end_headers()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    port = int(args[0]) if args else 8765
    url = f"http://127.0.0.1:{port}/oasis-music.html"
    try:
        server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        print(f"Port {port} is busy - the server is probably already running.")
        print(f"Open {url}  (or run: python3 server.py {port + 1})")
        return 1
    LOGS.mkdir(exist_ok=True)
    LATEST.write_text("")
    print(f"Oasis Dance is running: {url}")
    print(f"Logs -> logs/{SESSION.name}.  Press Ctrl+C to stop.")
    if "--no-open" not in sys.argv:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
