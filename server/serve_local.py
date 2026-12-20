"""Arranca o servidor de jogo local e termina quando o launcher fecha stdin."""
import argparse
import os
import sys
from threading import Thread

import uvicorn


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    os.environ["TRONO_REQUIRE_AUTH"] = "1"
    server = uvicorn.Server(uvicorn.Config(
        "main:app", host="127.0.0.1", port=args.port, timeout_graceful_shutdown=5,
        ws_max_size=65536
    ))

    def wait_for_launcher():
        sys.stdin.read()
        server.should_exit = True

    Thread(target=wait_for_launcher, daemon=True).start()
    server.run()


if __name__ == "__main__":
    main()
