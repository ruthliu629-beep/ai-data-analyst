from __future__ import annotations

import json
from pathlib import Path
from threading import Lock
from typing import Any


class BillingRepository:
    def __init__(self, storage_file: str) -> None:
        self.storage_path = Path(storage_file)
        self._lock = Lock()

    def get_by_user_id(self, user_id: str) -> dict[str, Any] | None:
        data = self._read()
        users = data.get("users", {})
        return users.get(user_id)

    def get_by_customer_id(self, customer_id: str) -> dict[str, Any] | None:
        data = self._read()
        customers = data.get("customers", {})
        user_id = customers.get(customer_id)
        if not user_id:
            return None
        return data.get("users", {}).get(user_id)

    def upsert_user_state(self, state: dict[str, Any]) -> dict[str, Any]:
        user_id = state["user_id"]
        customer_id = state.get("customer_id")
        subscription_id = state.get("subscription_id")

        with self._lock:
            data = self._read()
            users = data.setdefault("users", {})
            customers = data.setdefault("customers", {})
            subscriptions = data.setdefault("subscriptions", {})

            existing = users.get(user_id, {})
            merged = {**existing, **state}
            users[user_id] = merged

            if customer_id:
                customers[customer_id] = user_id
            if subscription_id:
                subscriptions[subscription_id] = user_id

            self._write(data)
            return merged

    def link_customer(self, user_id: str, customer_id: str, email: str | None) -> dict[str, Any]:
        state = {
            "user_id": user_id,
            "email": email,
            "customer_id": customer_id,
        }
        return self.upsert_user_state(state)

    def list_plans_cache(self) -> dict[str, Any]:
        data = self._read()
        return data.get("plans", {})

    def store_plan_snapshot(self, plan_key: str, payload: dict[str, Any]) -> None:
        with self._lock:
            data = self._read()
            plans = data.setdefault("plans", {})
            plans[plan_key] = payload
            self._write(data)

    def _read(self) -> dict[str, Any]:
        if not self.storage_path.exists():
            return {"users": {}, "customers": {}, "subscriptions": {}, "plans": {}}

        try:
            raw = self.storage_path.read_text(encoding="utf-8")
            if not raw.strip():
                return {"users": {}, "customers": {}, "subscriptions": {}, "plans": {}}
            return json.loads(raw)
        except (OSError, json.JSONDecodeError):
            return {"users": {}, "customers": {}, "subscriptions": {}, "plans": {}}

    def _write(self, data: dict[str, Any]) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(
            json.dumps(data, ensure_ascii=True, indent=2),
            encoding="utf-8",
        )
