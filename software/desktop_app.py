"""
AeroScope-256 — Standalone Windows Desktop Launcher (.exe entry point)
Starts the local Flask server on an ephemeral free port and opens a native
Windows WebView2 window displaying the 100% offline 3D KiCad PCB + ADS-1022B Simulator.
"""

from __future__ import annotations

import socket
import threading
import time
import webbrowser

from web_app import create_app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def main() -> None:
    port = _find_free_port()
    app = create_app()

    server_thread = threading.Thread(
        target=lambda: app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False, threaded=True),
        daemon=True,
    )
    server_thread.start()
    time.sleep(0.45)

    url = f"http://127.0.0.1:{port}"
    try:
        import webview  # type: ignore

        webview.create_window(
            "AeroScope-256 — 3D PCB & AA TECH ADS-1022B Simülatörü (Aksu Uçak Bakım MTAL)",
            url,
            width=1380,
            height=840,
            min_size=(960, 620),
            background_color="#090e15",
        )
        webview.start()
    except Exception:
        webbrowser.open(url)
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
    finally:
        app.config["ENGINE"].shutdown()


if __name__ == "__main__":
    main()
