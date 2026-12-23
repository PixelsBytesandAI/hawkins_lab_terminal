import time
from pathlib import Path

from arduino.app_bricks.web_ui import WebUI
from arduino.app_utils import App, Bridge, Logger

from admin import Admin
from session import Session
from store import Store

logger = Logger("Hawkins")
DATA = Path(__file__).resolve().parent.parent / "data"

LOG_EVENTS = True       # timing log in the app log; set False once the speed problem is found
SLOW_MS = 100           # flag any handler or screen request slower than this


def on_grant(user):
    # Your access action goes here (a lock, a relay, a message). It runs once per grant.
    logger.info(f"Access granted: {user['name']}")


# ---- timing log ----
_last_state = [None, time.monotonic()]
_last_health = [None, None]       # time, (rfid_ok, finger_ok)


def note_state():
    """Logs each screen state change and how long the previous state lasted."""
    if not LOG_EVENTS:
        return
    now = time.monotonic()
    state = session.state
    if state != _last_state[0]:
        logger.info(f"state {_last_state[0]} -> {state} (after {(now - _last_state[1]) * 1000:.0f} ms)")
        _last_state[0], _last_state[1] = state, now


def send(method, *args):
    t = time.monotonic()
    Bridge.notify(method, *args)
    if LOG_EVENTS:
        ms = (time.monotonic() - t) * 1000
        logger.info(f"-> {method} {args}" + (f"  SLOW send {ms:.0f} ms" if ms >= SLOW_MS else ""))


def logged(name, fn):
    """Wraps a handler for an event from the microcontroller."""
    def handler(*args):
        t = time.monotonic()
        if LOG_EVENTS:
            logger.info(f"<- {name} {args}")
        result = fn(*args)
        if LOG_EVENTS:
            ms = (time.monotonic() - t) * 1000
            if ms >= SLOW_MS:
                logger.info(f"SLOW {name} handler {ms:.0f} ms")
            note_state()
        return result
    return handler


def on_health(boot_id, rfid_ok, finger_ok, capacity, badge):
    # Health arrives every second, so log it only when something is off.
    now = time.monotonic()
    if LOG_EVENTS:
        last, ok = _last_health
        if last is not None and now - last > 1.8:
            logger.info(f"health late: {now - last:.1f} s since the last one (microcontroller busy?)")
        if ok != (bool(rfid_ok), bool(finger_ok)):
            logger.info(f"health: RFID {'OK' if rfid_ok else 'FAIL'}, PRINT {'OK' if finger_ok else 'FAIL'}")
    _last_health[0], _last_health[1] = now, (bool(rfid_ok), bool(finger_ok))
    session.health(boot_id, rfid_ok, finger_ok, capacity, badge)
    note_state()


def view():
    t = time.monotonic()
    v = session.view()
    ms = (time.monotonic() - t) * 1000
    if LOG_EVENTS and ms >= SLOW_MS:
        logger.info(f"SLOW screen request {ms:.0f} ms")
    return v


store = Store(DATA / "users.json")
session = Session(store, send, on_grant)
admin = Admin(session, store, lambda m, *a: Bridge.call(m, *a, timeout=3), DATA / "admin_pin.txt")

Bridge.provide("badge", logged("badge", session.badge_present))
Bridge.provide("badge_gone", logged("badge_gone", lambda _: session.badge_removed()))
Bridge.provide("finger", logged("finger", session.finger))
Bridge.provide("enroll", logged("enroll", session.enroll_event))
Bridge.provide("health", on_health)

ui = WebUI(cors_origins="")
ui.expose_api("GET", "/api/state", view)


def cancel(req: dict):
    session.cancel()
    return {"ok": True}


def admin_request(req: dict):
    return admin.handle(req)


ui.expose_api("POST", "/api/cancel", cancel)
ui.expose_api("POST", "/api/admin", admin_request)

logger.info(f"Setup page: http://<board address>:7000/admin.html   PIN: {admin.pin}")


def loop():
    session.tick()
    note_state()            # catches timer changes: expired, result screens ending
    time.sleep(0.05)


App.run(user_loop=loop)
