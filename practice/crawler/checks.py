def check_same_site(m):
    home = "https://shop.example/a/"
    assert m.same_site(home, "/prices#top") == "https://shop.example/prices"
    assert m.same_site(home, "https://other.example/x") is None
    assert m.same_site(home, "mailto:a@shop.example") is None
    assert m.same_site(home, "https://shop.example.evil.example/") is None, "compare the whole host"


def check_safe_address(m):
    assert m.safe_address("8.8.8.8")
    for bad in ("127.0.0.1", "10.0.0.5", "192.168.1.1", "169.254.169.254", "::1", "0.0.0.0", "::ffff:127.0.0.1"):
        assert not m.safe_address(bad), f"{bad} must be refused"


def check_follow(m):
    hosts = {"good.example": ["8.8.8.8"], "evil.example": ["8.8.4.4"], "mixed.example": ["8.8.8.8", "10.0.0.1"]}
    pages = {
        "https://good.example/": (302, "/home"), "https://good.example/home": (200, "hello"),
        "https://evil.example/": (302, "http://169.254.169.254/keys"), "https://good.example/loop": (302, "/loop"),
        "https://mixed.example/": (200, "x"),
    }
    seen = []

    def fetch(url):
        seen.append(url)
        return pages.get(url, (200, "SECRET"))

    def resolve(host):
        return hosts.get(host, [host])

    assert m.follow("https://good.example/", resolve, fetch) == "hello"
    for bad in ("https://evil.example/", "https://mixed.example/"):
        try:
            m.follow(bad, resolve, fetch)
        except PermissionError:
            continue
        raise AssertionError(f"{bad} must raise PermissionError")
    assert not any("169.254" in url for url in seen), "the secret address was fetched"
    try:
        m.follow("https://good.example/loop", resolve, fetch)
    except RuntimeError:
        return
    raise AssertionError("an endless redirect must raise RuntimeError")
