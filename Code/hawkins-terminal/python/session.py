"""Session controller: decides who gets in. No hardware or web code in here.

Every method may be called from a different thread, so all take one lock.
"""
import threading
import time

FINGER_WINDOW_S = 15.0
RESULT_S = 3.0
HEALTH_TIMEOUT_S = 6.0      # no word from the microcontroller for this long = reader error
SETUP_IDLE_S = 300.0
MIN_CONFIDENCE = 50

TEXT = {
    "idle": "TAP BADGE",
    "finger": "BADGE VERIFIED — SCAN FINGERPRINT",
    "granted": "IDENTITY VERIFIED — ACCESS GRANTED",
    "alert": "CONTAINMENT ALERT",
    "badge_denied": "BADGE DENIED",
    "enrollment": "ENROLLMENT REQUIRED",
    "mismatch": "IDENTITY MISMATCH",
    "unknown_finger": "FINGERPRINT NOT RECOGNIZED",
    "expired": "SESSION EXPIRED — TAP BADGE",
    "checking": "CHECKING BADGE",
    "remove": "REMOVE BADGE",
    "error": "READER ERROR",
    "setup": "SETUP MODE",
}
SCENE = {
    "finger": "finger", "granted": "granted", "alert": "alert",
    "badge_denied": "denied", "enrollment": "denied", "mismatch": "denied",
    "unknown_finger": "denied", "error": "error", "setup": "enroll",
}


class Session:
    def __init__(self, store, send, on_grant=lambda user: None, clock=time.monotonic):
        self.store = store          # needs lookup(badge) -> user dict or None
        self.send = send            # send(method, *args) to the microcontroller
        self.on_grant = on_grant
        self.clock = clock
        self.lock = threading.RLock()
        self.number = 0
        self.pending = None         # user dict while waiting for a finger
        self.pending_badge = None
        self.user_name = ""
        self.deadline = 0.0
        self.hint = ""
        self.badge = None           # badge on the pad now
        self.last_seen_badge = None  # for the setup page
        self.health_at = None
        self.boot_id = None
        self.rfid_ok = self.finger_ok = False
        self.capacity = 64
        self.enroll_state = ""
        self.enroll_token = 0
        self.enroll_job = None      # (user_id, slot)
        self.state = None
        self.scene = None           # last light pattern sent to the microcontroller
        self._enter("error")

    # ---- state changes ----
    def _enter(self, state, hold=None):
        if state not in ("finger",):
            self._clear_pending()
        if state in ("idle", "finger", "error", "setup", "remove"):
            self.user_name = self.user_name if state == "finger" else ""
        self.hint = ""
        self._scene(SCENE.get(state, "idle"))
        self.state = state
        self.deadline = self.clock() + hold if hold is not None else None

    def _scene(self, name):
        # Only send a pattern that changed: every pattern is a command to the R503's
        # ring light, and two in a row made it miss its next reply.
        if name != self.scene:
            self.scene = name
            self.send("scene", name)

    def _clear_pending(self):
        if self.pending is not None:
            self.send("disarm")
        self.pending = self.pending_badge = None
        self.number += 1            # results for the old number are now stale

    def _result(self, state, name=""):
        self._enter(state, RESULT_S)
        self.user_name = name

    def _next(self):
        """After a result: wait for an empty pad, then ask for a fresh tap."""
        self._enter("remove" if self.badge else "idle")

    # ---- events from the microcontroller ----
    def badge_present(self, badge):
        with self.lock:
            same = badge == self.badge
            self.badge = badge
            self.last_seen_badge = badge
            if same:
                return
            if self.state == "finger":
                if badge == self.pending_badge:
                    return          # same badge again: never restarts the timer
                self._enter("checking")
                self._validate(badge)
            elif self.state == "idle":
                self._validate(badge)

    def _validate(self, badge):
        user = self.store.lookup(badge)
        if user is None or not user["active"]:
            self._result("badge_denied")
        elif not user["slots"]:
            self._result("enrollment", user["name"])
        else:
            self._enter("checking")
            self.pending, self.pending_badge = user, badge
            self.user_name = user["name"]
            self._enter("finger", FINGER_WINDOW_S)
            self.send("arm", self.number)

    def badge_removed(self):
        with self.lock:
            self.badge = None
            if self.state == "remove":
                self._enter("idle")

    def finger(self, number, result, slot, confidence):
        with self.lock:
            if self.state != "finger" or number != self.number:
                return              # stale, or nobody asked
            if self.clock() >= self.deadline:
                self._result("expired")
                return
            if result == "poor" or (result == "match" and confidence < MIN_CONFIDENCE):
                self.hint = "TRY FINGER AGAIN"
                if result == "match":
                    self.send("arm", self.number)
                return
            if result != "match":
                self._result("unknown_finger")
                return
            # Read the record again: it must still be active and own this finger.
            user = self.store.lookup(self.pending_badge)
            if user is None or not user["active"] or user["id"] != self.pending["id"] \
                    or slot not in user["slots"]:
                self._result("mismatch")
                return
            if user["containment"]:
                self._result("alert", user["name"])
            else:
                self._result("granted", user["name"])
                self.on_grant(user)

    def health(self, boot_id, rfid_ok, finger_ok, capacity, badge):
        with self.lock:
            rebooted = boot_id != self.boot_id
            self.boot_id = boot_id
            self.health_at = self.clock()
            self.rfid_ok, self.finger_ok = bool(rfid_ok), bool(finger_ok)
            self.capacity = int(capacity)
            self.badge = badge or None
            if rebooted:
                self._stop_enroll("reader restarted")
                self.scene = None   # a restarted microcontroller has no pattern
                if self.state == "setup":
                    self._scene("enroll")
                else:
                    self._enter("error")
            if not (self.rfid_ok and self.finger_ok):
                self._fault()
            elif self.state == "error":
                self._next()

    def _fault(self):
        self._stop_enroll("reader error")
        if self.state not in ("error", "setup"):
            self._enter("error")

    # ---- screen and timer ----
    def cancel(self):
        with self.lock:
            if self.state == "finger":
                self._result("expired")

    def tick(self):
        with self.lock:
            now = self.clock()
            if self.health_at is None or now - self.health_at > HEALTH_TIMEOUT_S:
                self.rfid_ok = self.finger_ok = False
                self._fault()
            if self.deadline is None or now < self.deadline:
                return
            if self.state == "finger":
                self._result("expired")
            elif self.state == "setup":
                self.leave_setup()
            else:
                self._next()

    def view(self):
        with self.lock:
            left = max(0.0, self.deadline - self.clock()) if self.state == "finger" else None
            return {"state": self.state, "text": self.hint or TEXT[self.state],
                    "name": self.user_name, "left": left, "window": FINGER_WINDOW_S,
                    "rfid_ok": self.rfid_ok, "finger_ok": self.finger_ok}

    # ---- setup mode ----
    def enter_setup(self):
        with self.lock:
            if self.state != "setup":
                self.last_seen_badge = None
            self._enter("setup", SETUP_IDLE_S)

    def leave_setup(self):
        with self.lock:
            self._stop_enroll("")
            if self.state == "setup":
                self._next() if self.rfid_ok and self.finger_ok else self._enter("error")

    def start_enroll(self, user_id):
        with self.lock:
            if self.state != "setup":
                raise ValueError("Not in setup mode")
            if not self.finger_ok:
                raise ValueError("Fingerprint reader not found")
            if self.enroll_job:
                raise ValueError("An enrollment is already running")
            slot = self.store.free_slot(self.capacity)
            self.enroll_token += 1
            self.enroll_job = (user_id, slot)
            self.enroll_state = "Lift your finger off the reader"
            self.send("enroll_start", self.enroll_token, slot)

    def _stop_enroll(self, why):
        if self.enroll_job:
            self.send("enroll_cancel")
            self.enroll_state = f"Enrollment stopped: {why}" if why else ""
        self.enroll_job = None

    def enroll_event(self, token, what, slot):
        with self.lock:
            if not self.enroll_job or token != self.enroll_token or slot != self.enroll_job[1]:
                return
            self.enroll_state = {
                "place": "Place a finger on the reader", "lift": "Lift your finger",
                "again": "Place the same finger again", "saved": "Fingerprint saved",
                "duplicate": "Already on the reader. Use another finger, or erase the reader first",
                "nomatch": "The two scans did not match. Try again",
                "timeout": "Timed out. Try again"}.get(what, "Reader error. Try again")
            if what in ("place", "lift", "again"):
                return
            user_id, _ = self.enroll_job
            self.enroll_job = None
            if what == "saved":
                self.store.add_slot(user_id, slot)
