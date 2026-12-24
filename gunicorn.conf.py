import os
import subprocess
import sys

bind = f"0.0.0.0:{os.getenv('PORT', '5000')}"
workers = int(os.getenv("WEB_WORKERS", "2"))
threads = int(os.getenv("WEB_THREADS", "4"))
timeout = int(os.getenv("WEB_TIMEOUT_SECONDS", "60"))
accesslog = "-"
errorlog = "-"
capture_output = True

_worker_process = None


def on_starting(server):
    global _worker_process
    _worker_process = subprocess.Popen(
        [sys.executable, "-m", "yt_dlp_host.worker"]
    )
    server.log.info(
        "yt-dlp background worker started (pid=%s)",
        _worker_process.pid
    )


def on_exit(server):
    if _worker_process is not None and _worker_process.poll() is None:
        server.log.info("Stopping yt-dlp background worker")
        _worker_process.terminate()
        try:
            _worker_process.wait(timeout=20)
        except subprocess.TimeoutExpired:
            _worker_process.kill()
            _worker_process.wait()
