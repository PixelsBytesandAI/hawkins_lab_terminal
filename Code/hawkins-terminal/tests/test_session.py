"""The guide's authentication acceptance tests, run without hardware.

    py -m unittest discover -s tests      (from the hawkins-terminal folder)
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
from admin import Admin  # noqa: E402
from session import Session  # noqa: E402
from store import Store  # noqa: E402

ANN, BOB, EL, NEW, OFF = "AAAAAAAA", "BBBBBBBB", "11111111", "CCCCCCCC", "DDDDDDDD"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.now, self.sent, self.grants = 100.0, [], []
        self.store = Store(self.dir / "users.json")
        for i, (name, badge, cont, slot) in enumerate(
                [("Ann", ANN, False, 1), ("Bob", BOB, False, 2), ("Subject 011", EL, True, 11),
                 ("New", NEW, False, None), ("Off", OFF, False, 4)], 1):
            self.store.add(name, badge, cont)
            if slot:
                self.store.add_slot(i, slot)
        self.store.set_active(5, False)
        self.s = Session(self.store, lambda *a: self.sent.append(a), self.grants.append,
                         lambda: self.now)
        self.beat()

    def tearDown(self):
        self.tmp.cleanup()

    def beat(self, rfid=True, finger=True, boot=1):
        self.s.health(boot, rfid, finger, 200, self.s.badge or "")

    def wait(self, secs):
        for _ in range(int(secs * 10)):
            self.now += 0.1
            self.beat()
            self.s.tick()

    def state(self, expected):
        self.assertEqual(self.s.state, expected)

    def scan(self, slot, conf=150):
        self.s.finger(self.s.number, "match", slot, conf)


class Acceptance(Base):
    def test_finger_before_badge(self):
        self.scan(1)
        self.state("idle")
        self.assertEqual(self.grants, [])

    def test_unknown_and_disabled_badges(self):
        for badge in ("99999999", OFF):
            self.s.badge_present(badge)
            self.state("badge_denied")
            self.assertNotIn("arm", [m[0] for m in self.sent])
            self.s.badge_removed()
            self.wait(3.2)
            self.state("idle")

    def test_badge_without_finger(self):
        self.s.badge_present(NEW)
        self.state("enrollment")

    def test_badge_alone_never_grants(self):
        self.s.badge_present(ANN)
        self.state("finger")
        self.wait(40)
        self.assertEqual(self.grants, [])

    def test_correct_finger_grants_once(self):
        self.s.badge_present(ANN)
        n = self.s.number
        self.scan(1)
        self.state("granted")
        self.s.finger(n, "match", 1, 150)
        self.assertEqual(len(self.grants), 1)

    def test_other_users_finger(self):
        self.s.badge_present(ANN)
        self.scan(2)
        self.state("mismatch")
        self.assertEqual(self.grants, [])

    def test_no_match_clears(self):
        self.s.badge_present(ANN)
        self.s.finger(self.s.number, "nomatch", 0, 0)
        self.state("unknown_finger")
        self.assertIsNone(self.s.pending)

    def test_poor_scan_same_window(self):
        self.s.badge_present(ANN)
        end = self.s.deadline
        self.wait(2)
        self.s.finger(self.s.number, "poor", 0, 0)
        self.assertEqual(self.s.view()["text"], "TRY FINGER AGAIN")
        self.assertEqual(self.s.deadline, end)
        self.scan(1)
        self.state("granted")

    def test_low_confidence_rearms(self):
        self.s.badge_present(ANN)
        self.scan(1, conf=10)
        self.state("finger")
        self.assertEqual(self.sent[-1], ("arm", self.s.number))

    def test_timeout(self):
        self.s.badge_present(ANN)
        self.wait(14.5)
        self.state("finger")
        self.wait(0.7)
        self.state("expired")
        self.assertIsNone(self.s.pending)
        self.assertIn(("disarm",), self.sent)

    def test_late_scan_before_tick(self):
        self.s.badge_present(ANN)
        self.now += 15.1
        self.scan(1)
        self.state("expired")
        self.assertEqual(self.grants, [])

    def test_cancel(self):
        self.s.badge_present(ANN)
        self.s.cancel()
        self.state("expired")
        self.assertIsNone(self.s.pending)

    def test_reader_fault_and_recovery(self):
        for kw in ({"rfid": False}, {"finger": False}):
            self.s.badge_present(ANN)
            n = self.s.number
            self.beat(**kw)
            self.state("error")
            self.s.finger(n, "match", 1, 150)
            self.assertEqual(self.grants, [])
            self.beat()
            self.state("remove")
            self.s.badge_removed()
            self.state("idle")

    def test_mcu_goes_quiet(self):
        self.s.badge_present(ANN)
        self.now += 7
        self.s.tick()
        self.state("error")
        self.assertIsNone(self.s.pending)

    def test_mcu_restart(self):
        self.s.badge_present(ANN)
        self.beat(boot=2)
        self.state("remove")
        self.assertIsNone(self.s.pending)

    def test_linux_restart_with_badge_on_pad(self):
        s = Session(self.store, lambda *a: None, self.grants.append, lambda: self.now)
        s.health(1, True, True, 200, ANN)
        self.assertEqual(s.state, "remove")

    def test_held_badge_does_not_extend(self):
        self.s.badge_present(ANN)
        end, n = self.s.deadline, self.s.number
        self.wait(5)
        self.s.badge_present(ANN)
        self.s.badge_removed()
        self.s.badge_present(ANN)
        self.assertEqual((self.s.deadline, self.s.number), (end, n))

    def test_different_badge_restarts(self):
        self.s.badge_present(ANN)
        old = self.s.number
        self.s.badge_present(BOB)
        self.state("finger")
        self.assertEqual(self.s.pending["name"], "Bob")
        self.s.finger(old, "match", 1, 150)
        self.state("finger")
        self.scan(1)
        self.state("mismatch")

    def test_different_bad_badge_denied(self):
        self.s.badge_present(ANN)
        self.s.badge_present("99999999")
        self.state("badge_denied")

    def test_stale_result_same_user(self):
        self.s.badge_present(ANN)
        old = self.s.number
        self.s.cancel()
        self.s.badge_removed()
        self.wait(3.2)
        self.s.badge_present(ANN)
        self.assertNotEqual(old, self.s.number)
        self.s.finger(old, "match", 1, 150)
        self.state("finger")

    def test_arm_carries_current_number(self):
        self.s.badge_present(ANN)
        self.assertEqual(self.sent[-1], ("arm", self.s.number))

    def test_removal_required_after_result(self):
        self.s.badge_present(ANN)
        self.scan(1)
        self.wait(3.2)
        self.state("remove")
        self.s.badge_present(ANN)
        self.s.badge_present(BOB)
        self.state("remove")
        self.s.badge_removed()
        self.state("idle")

    def test_subject_011(self):
        self.s.badge_present(EL)
        n = self.s.number
        self.scan(11)
        self.state("alert")
        self.s.finger(n, "match", 11, 150)
        self.assertEqual(self.grants, [])
        self.assertEqual(sum(m == ("scene", "alert") for m in self.sent), 1)

    def test_badge_sends_one_light_pattern(self):
        # Each pattern is an R503 ring command; an extra "idle" before "finger" made it stall.
        self.sent.clear()
        self.s.badge_present(ANN)
        self.assertEqual([m for m in self.sent if m[0] == "scene"], [("scene", "finger")])

    def test_restarted_microcontroller_gets_pattern_again(self):
        self.sent.clear()
        self.beat(boot=2)
        self.assertIn(("scene", "error"), self.sent)

    def test_subject_011_failures(self):
        self.s.badge_present(EL)
        self.scan(1)
        self.state("mismatch")
        self.s.badge_removed()
        self.wait(3.2)
        self.store.set_active(3, False)
        self.s.badge_present(EL)
        self.state("badge_denied")

    def test_disabled_during_window(self):
        self.s.badge_present(ANN)
        self.store.set_active(1, False)
        self.scan(1)
        self.state("mismatch")
        self.assertEqual(self.grants, [])


class Setup(Base):
    def setUp(self):
        super().setUp()
        self.calls = []
        self.a = Admin(self.s, self.store, lambda *c: self.calls.append(c) or True,
                       self.dir / "pin.txt", lambda: self.now)

    def do(self, action, **kw):
        return self.a.handle({"pin": self.a.pin, "action": action, **kw})

    def test_pin_and_lockout(self):
        for _ in range(5):
            self.assertFalse(self.a.handle({"pin": "nope", "action": "open"})["ok"])
        self.assertFalse(self.do("open")["ok"])
        self.now += 61
        self.assertTrue(self.do("open")["ok"])

    def test_enroll_flow(self):
        self.do("open")
        self.s.badge_present("EEEEEEEE")
        r = self.do("poll")
        self.assertEqual(r["badge"], "EEEEEEEE")
        uid = self.do("add", name="Eve", badge=r["badge"])["users"][-1]["id"]
        self.do("enroll", id=uid)
        _, token, slot = self.sent[-1]
        self.assertNotIn(slot, (1, 2, 4, 11))
        for step in ("place", "lift", "again"):
            self.s.enroll_event(token, step, slot)
        self.assertEqual(self.store.lookup("EEEEEEEE")["slots"], [])
        self.s.enroll_event(token, "saved", slot)
        self.assertEqual(Store(self.dir / "users.json").lookup("EEEEEEEE")["slots"], [slot])
        self.do("exit")
        self.state("remove")

    def test_old_enroll_event_ignored(self):
        self.do("open")
        self.do("enroll", id=4)
        _, token, slot = self.sent[-1]
        self.do("exit")
        self.s.enroll_event(token, "saved", slot)
        self.assertEqual(self.store.lookup(NEW)["slots"], [])

    def test_setup_blocks_access(self):
        self.s.badge_present(ANN)
        n = self.s.number
        self.do("open")
        self.s.finger(n, "match", 1, 150)
        self.state("setup")
        self.assertEqual(self.grants, [])

    def test_remove_user_erases_print(self):
        self.do("remove", id=1)
        self.assertIn(("erase_slot", 1), self.calls)
        self.assertIsNone(self.store.lookup(ANN))

    def test_duplicate_badge_rejected(self):
        self.assertFalse(self.do("add", name="X", badge=ANN)["ok"])


if __name__ == "__main__":
    unittest.main()
