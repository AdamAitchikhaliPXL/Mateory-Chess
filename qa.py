"""Run the browser suite against a clean ephemeral database, never the main library."""
import os
from pathlib import Path
import subprocess
import threading
import time
from tempfile import TemporaryDirectory

import uvicorn


def run():
    Path("data").mkdir(exist_ok=True)
    with TemporaryDirectory(dir="data") as folder:
        os.environ["DB_URL"] = f"sqlite:///{Path(folder).resolve().as_posix()}/qa.db"
        config = uvicorn.Config("src.api:app", host="127.0.0.1", port=0, log_level="warning")
        server = uvicorn.Server(config)
        worker = threading.Thread(target=server.run)
        worker.start()
        try:
            while not server.started:
                if not worker.is_alive():
                    raise RuntimeError("QA server kon niet starten.")
                time.sleep(.1)
            port = server.servers[0].sockets[0].getsockname()[1]
            subprocess.run(["node", "web/qa.mjs", str(port)], check=True)
        finally:
            server.should_exit = True
            worker.join()


if __name__ == "__main__":
    run()
