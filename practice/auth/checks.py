import hashlib
import hmac


def check_token_to_store(m):
    assert m.token_to_store("abc") == hashlib.sha256(b"abc").hexdigest()


def check_read_signed(m):
    def sign(value):
        return value + "." + hmac.new(b"key", value.encode(), hashlib.sha256).hexdigest()

    assert m.read_signed(sign("shop-1"), "key") == "shop-1"
    assert m.read_signed(sign("a.b"), "key") == "a.b", "the value may contain a dot"
    assert m.read_signed(sign("shop-1").replace("shop-1", "shop-2"), "key") is None, "changed value"
    assert m.read_signed(sign("shop-1"), "other") is None, "wrong secret"
    assert m.read_signed("no-dot", "key") is None


def check_allow(m):
    good = {"session": "s", "csrf": "t"}
    assert m.allow("GET", {}, {}, "owner", {"owner"}) == 401
    assert m.allow("GET", good, {}, "owner", {"owner"}) == 200, "reading needs no CSRF token"
    assert m.allow("POST", good, {}, "owner", {"owner"}) == 403, "no header"
    assert m.allow("POST", good, {"X-CSRF-Token": "x"}, "owner", {"owner"}) == 403
    assert m.allow("POST", {"session": "s"}, {"X-CSRF-Token": ""}, "owner", {"owner"}) == 403, "empty = empty is not a match"
    assert m.allow("DELETE", good, {"X-CSRF-Token": "t"}, "owner", {"owner"}) == 200
    assert m.allow("POST", good, {"X-CSRF-Token": "t"}, "reviewer", {"owner", "staff"}) == 403
