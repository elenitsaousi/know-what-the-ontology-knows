"""Start the local review UI on http://127.0.0.1:8765 and open the browser."""

import argparse
import threading
import webbrowser

from src.ui.server import HOST, PORT, App, make_server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser window")
    arguments = parser.parse_args()
    try:
        server = make_server(App(), PORT)
    except OSError as error:
        parser.exit(1, f"Error: cannot listen on {HOST}:{PORT} ({error}). Is the UI already running?\n")
    url = f"http://{HOST}:{PORT}/"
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
