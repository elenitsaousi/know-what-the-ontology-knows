"""Start the review UI with the benchmark-v2 additions on http://127.0.0.1:8765."""

import argparse
import threading
import webbrowser

from src.ui.server import HOST, PORT
from src.ui_v2.server import ReviewApp, make_server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser window")
    parser.add_argument("--port", type=int, default=PORT)
    arguments = parser.parse_args()
    try:
        server = make_server(ReviewApp(), arguments.port)
    except OSError as error:
        parser.exit(1, f"Error: cannot listen on {HOST}:{arguments.port} ({error}). Is the UI already running?\n")
    url = f"http://{HOST}:{arguments.port}/"
    print(f"Serving {url} (Ctrl+C to stop)")
    if not arguments.no_browser:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
