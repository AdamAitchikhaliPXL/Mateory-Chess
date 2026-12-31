"""Start a private local server. Only this launcher listens to the stop signal."""
from pathlib import Path
import threading
import time
import uuid

import uvicorn


def run():
    data = Path("data")
    data.mkdir(exist_ok=True)
    instance = data / "instance"
    token = str(uuid.uuid4())
    server = uvicorn.Server(uvicorn.Config("src.api:app", host="127.0.0.1", port=8765))

    def monitor():
        while not server.started and not server.should_exit:
            time.sleep(.1)
        if not server.started:
            return
        instance.write_text(token, encoding="ascii")
        while not server.should_exit:
            if (data / (token + ".stop")).exists():
                server.should_exit = True
                break
            time.sleep(.25)

    threading.Thread(target=monitor, daemon=True).start()
    try:
        server.run()
    finally:
        if instance.exists() and instance.read_text() == token:
            instance.unlink()
        (data / (token + ".stop")).unlink(missing_ok=True)


if __name__ == "__main__":
    run()
