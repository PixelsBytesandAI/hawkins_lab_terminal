"""Runs the real screens and session logic on a PC, with no board.

    py tests/simulator.py        then open http://localhost:7000

Fake the hardware by opening these addresses in another tab:
    /sim/badge/AAAAAAAA   /sim/gone   /sim/match/1   /sim/nomatch   /sim/poor
    /sim/fault            /sim/ok
Users: Ann AAAAAAAA (print 1), Subject 011 11111111 (print 11), New CCCCCCCC (no print).
Setup PIN: 000000
"""
import json
import sys
import tempfile
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python"))
from admin import Admin  # noqa: E402
from session import Session  # noqa: E402
from store import Store  # noqa: E402

tmp = Path(tempfile.mkdtemp())
(tmp / "pin.txt").write_text("000000")
store = Store(tmp / "users.json")
store.add("Dr. Ann Reed", "AAAAAAAA")
store.add_slot(1, 1)
store.add("Subject 011", "11111111", True)
store.add_slot(2, 11)
store.add("New Hire", "CCCCCCCC")
ok = True


def send(method, *args):
    print("to board:", method, *args, flush=True)
    if method == "enroll_start":
        def run():
            for step in ("place", "lift", "again", "saved"):
                time.sleep(1)
                session.enroll_event(args[0], step, args[1])
        threading.Thread(target=run, daemon=True).start()


session = Session(store, send, lambda u: print("GRANTED", u["name"], flush=True))
admin = Admin(session, store, lambda *a: print("call:", *a, flush=True) or True, tmp / "pin.txt")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a):
        super().__init__(*a, directory=str(ROOT / "assets"))

    def log_message(self, *a):
        pass

    def reply(self, obj):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(obj).encode())

    def do_GET(self):
        global ok
        if self.path == "/api/state":
            return self.reply(session.view())
        if self.path.startswith("/sim/"):
            cmd, *arg = self.path[5:].split("/")
            if cmd == "badge":
                session.badge_present(arg[0])
            elif cmd == "gone":
                session.badge_removed()
            elif cmd == "match":
                session.finger(session.number, "match", int(arg[0]), 150)
            elif cmd in ("nomatch", "poor"):
                session.finger(session.number, cmd, 0, 0)
            elif cmd in ("fault", "ok"):
                ok = cmd == "ok"
            return self.reply(session.view())
        super().do_GET()

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/cancel":
            session.cancel()
            return self.reply({"ok": True})
        self.reply(admin.handle(body))


def loop():
    while True:
        session.health(1, ok, ok, 200, session.badge or "")
        session.tick()
        time.sleep(0.1)


threading.Thread(target=loop, daemon=True).start()
ThreadingHTTPServer(("127.0.0.1", 7000), Handler).serve_forever()
