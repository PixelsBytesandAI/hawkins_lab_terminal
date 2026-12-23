"""Setup page actions. Every request carries the setup PIN."""
import hmac
import secrets
import threading
import time
from pathlib import Path


class Admin:
    def __init__(self, session, store, call, pin_path, clock=time.monotonic):
        self.session, self.store, self.call, self.clock = session, store, call, clock
        self.lock = threading.Lock()
        self.fails, self.locked_until = 0, 0.0
        path = Path(pin_path)
        if path.exists():
            self.pin = path.read_text(encoding="utf-8").strip()
        else:
            self.pin = ""
        if len(self.pin) < 6:
            self.pin = f"{secrets.randbelow(10**6):06d}"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(self.pin, encoding="utf-8")

    def handle(self, req):
        with self.lock:
            if self.clock() < self.locked_until:
                return {"ok": False, "error": "Too many wrong PINs. Wait a minute."}
            if not hmac.compare_digest(str(req.get("pin", "")).encode(), self.pin.encode()):
                self.fails += 1
                if self.fails >= 5:
                    self.fails, self.locked_until = 0, self.clock() + 60
                return {"ok": False, "error": "Wrong PIN"}
            self.fails = 0
            try:
                self._do(req.get("action"), req)
            except ValueError as e:
                return {"ok": False, "error": str(e), **self._view()}
            except Exception as e:      # the reader did not answer
                return {"ok": False, "error": f"Reader did not answer: {e}", **self._view()}
            return {"ok": True, **self._view()}

    def _view(self):
        s = self.session
        return {"users": self.store.list(), "badge": s.last_seen_badge, "enroll": s.enroll_state,
                "busy": s.enroll_job is not None, "setup": s.state == "setup"}

    def _do(self, action, req):
        s = self.session
        if action == "poll":
            return
        if action == "exit":
            s.leave_setup()
            return
        s.enter_setup()             # also restarts the idle timer
        if action == "open":
            return
        if action == "add":
            self.store.add(req.get("name", ""), req.get("badge", ""), req.get("containment", False))
        elif action == "active":
            self.store.set_active(req.get("id"), req.get("active"))
        elif action == "enroll":
            self.store._get(req.get("id"))
            s.start_enroll(req.get("id"))
        elif s.enroll_job:
            raise ValueError("Wait for the enrollment to finish")
        elif action == "remove":
            for slot in self.store.remove(req.get("id")):
                if not self.call("erase_slot", slot):
                    raise ValueError(f"User removed, but print {slot} is still on the reader")
        elif action == "erase_all":
            if not self.call("erase_all"):
                raise ValueError("The reader refused to erase")
            self.store.clear_slots()
        else:
            raise ValueError("Unknown action")
