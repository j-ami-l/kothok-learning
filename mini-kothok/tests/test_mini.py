"""Rules that must never break. Run: docker compose exec api python -m unittest discover -s tests"""

import json
import time
import unittest
import urllib.error
import urllib.request

API = "http://127.0.0.1:8000"


class Shop:
    """One logged-in workspace. Deletes the sources it made."""

    def __init__(self, name: str) -> None:
        self.cookie = ""
        self.made: list[str] = []
        self.call("POST", "/login", {"workspace": name})

    def call(self, method: str, path: str, data: object = None) -> tuple[int, object]:
        request = urllib.request.Request(
            API + path, json.dumps(data).encode() if data is not None else None,
            {"content-type": "application/json", "cookie": self.cookie}, method=method,
        )
        try:
            with urllib.request.urlopen(request) as response:
                if cookie := response.headers["set-cookie"]:
                    self.cookie = cookie.split(";")[0]
                return response.status, json.loads(response.read() or "null")
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read())

    def add(self, title: str, body: str) -> str:
        _, row = self.call("POST", "/sources", {"title": title, "body": body})
        self.made.append(row["id"])
        self.wait(lambda: self.status(row["id"]) == "done")
        return row["id"]

    def status(self, source_id: str) -> str:
        return next(s["status"] for s in self.call("GET", "/sources")[1] if s["id"] == source_id)

    def wait(self, ready) -> None:
        for _ in range(100):
            if ready():
                return
            time.sleep(0.1)
        raise AssertionError("waited 10 seconds")


class MiniKothok(unittest.TestCase):
    def shop(self, name: str) -> Shop:
        shop = Shop(name)
        self.addCleanup(lambda: [shop.call("DELETE", f"/sources/{s}") for s in shop.made])
        return shop

    def test_login_is_needed(self) -> None:
        shop = self.shop("red-shop")
        shop.cookie = "mini_session=00000000-0000-0000-0000-000000000000.forged"
        self.assertEqual(shop.call("GET", "/sources")[0], 401)

    def test_one_shop_cannot_touch_another(self) -> None:
        red, blue = self.shop("red-shop"), self.shop("blue-shop")
        secret = red.add("Secret", "Test secret: 1 taka")
        self.assertNotIn(secret, [s["id"] for s in blue.call("GET", "/sources")[1]])
        self.assertEqual(blue.call("POST", f"/sources/{secret}/approve")[0], 404)
        self.assertEqual(blue.call("DELETE", f"/sources/{secret}")[0], 404)
        self.assertEqual(red.status(secret), "done")

    def test_conflicting_values_cannot_both_be_approved(self) -> None:
        shop = self.shop("red-shop")
        first = shop.add("Page", "Test shipping: 60 taka")
        second = shop.add("PDF", "Test shipping: 80 taka")
        self.assertEqual(shop.call("POST", f"/sources/{first}/approve")[0], 200)
        self.assertEqual(shop.call("POST", f"/sources/{second}/approve")[0], 409)

    def test_bank_needs_a_reviewer(self) -> None:
        bank = self.shop("demo-bank")
        source = bank.add("Test", "Test card fee: 500 taka")
        _, made = bank.call("POST", f"/sources/{source}/approve")
        path = f"/versions/{made['version']}"
        bank.wait(lambda: bank.call("GET", f"{path}/report")[0] == 200)
        self.assertEqual(bank.call("POST", f"{path}/publish")[0], 409)
        self.assertEqual(bank.call("POST", f"{path}/reviewer-approve")[0], 200)


if __name__ == "__main__":
    unittest.main()
