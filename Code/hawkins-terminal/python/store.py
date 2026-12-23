"""Users on disk: badge -> user -> fingerprint slots. Saved in data/users.json."""
import copy
import json
import os
import re
import threading
from pathlib import Path


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.RLock()
        self.users = []
        self.next_id = 1
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.users, self.next_id = data["users"], data["next_id"]

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps({"next_id": self.next_id, "users": self.users}, indent=2),
                       encoding="utf-8")
        os.replace(tmp, self.path)

    def _get(self, user_id):
        for u in self.users:
            if u["id"] == user_id:
                return u
        raise ValueError("No such user")

    def lookup(self, badge):
        with self.lock:
            for u in self.users:
                if u["badge"] == badge:
                    return copy.deepcopy(u)
            return None

    def list(self):
        with self.lock:
            return copy.deepcopy(self.users)

    def add(self, name, badge, containment=False):
        with self.lock:
            name = str(name).strip()[:24]
            badge = str(badge).strip().upper()
            if not name:
                raise ValueError("Enter a name")
            if not re.fullmatch(r"([0-9A-F]{2}){4,10}", badge):
                raise ValueError("Tap a badge first")
            if self.lookup(badge):
                raise ValueError("That badge already belongs to someone")
            user = {"id": self.next_id, "name": name, "badge": badge, "active": True,
                    "containment": bool(containment), "slots": []}
            self.next_id += 1
            self.users.append(user)
            self._save()
            return copy.deepcopy(user)

    def set_active(self, user_id, active):
        with self.lock:
            self._get(user_id)["active"] = bool(active)
            self._save()

    def remove(self, user_id):
        """Removes the user and returns the slots to erase from the reader."""
        with self.lock:
            user = self._get(user_id)
            self.users.remove(user)
            self._save()
            return user["slots"]

    def add_slot(self, user_id, slot):
        with self.lock:
            # A slot has one owner only.
            for u in self.users:
                if slot in u["slots"]:
                    u["slots"].remove(slot)
            self._get(user_id)["slots"].append(slot)
            self._save()

    def clear_slots(self):
        with self.lock:
            for u in self.users:
                u["slots"] = []
            self._save()

    def free_slot(self, capacity):
        with self.lock:
            used = {s for u in self.users for s in u["slots"]}
            for slot in range(1, capacity):
                if slot not in used:
                    return slot
            raise ValueError("The fingerprint reader is full")
