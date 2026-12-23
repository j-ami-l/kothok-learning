"""Run: python -m unittest -v test_main"""

import unittest

from fastapi.testclient import TestClient

from main import User, app, current_user

OWNER, VIEWER = {"x-token": "red-owner"}, {"x-token": "red-viewer"}


class Lab(unittest.TestCase):
    def setUp(self) -> None:
        self.client = self.enterContext(TestClient(app))  # "with" runs the lifespan
        self.addCleanup(app.dependency_overrides.clear)

    def test_no_token_is_401(self) -> None:
        self.assertEqual(self.client.get("/api/v1/sources").status_code, 401)

    def test_viewer_may_read_but_not_write(self) -> None:
        self.assertEqual(self.client.get("/api/v1/sources", headers=VIEWER).status_code, 200)
        reply = self.client.post("/api/v1/sources", headers=VIEWER, json={"title": "x"})
        self.assertEqual((reply.status_code, reply.json()["code"]), (403, "forbidden"))

    def test_bad_body_is_422(self) -> None:
        for body in ({}, {"title": ""}, {"title": "x", "status": "done"}):
            self.assertEqual(self.client.post("/api/v1/sources", headers=OWNER, json=body).status_code, 422)

    def test_secret_never_leaves(self) -> None:
        self.assertNotIn("secret_key", self.client.get("/api/v1/sources/1", headers=OWNER).json())

    def test_replace_a_dependency(self) -> None:
        app.dependency_overrides[current_user] = lambda: User(name="Test", role="owner")
        self.assertEqual(self.client.post("/api/v1/sources", json={"title": "x"}).status_code, 201)

    def test_chat_streams_words(self) -> None:
        with self.client.websocket_connect("/ws") as socket:
            socket.send_text("Delivery?")
            self.assertEqual(socket.receive_json(), {"type": "delta", "text": "Delivery "})
