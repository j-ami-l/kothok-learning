def check_gzip_kb(m):
    assert m.gzip_kb(b"a" * 100_000) < 1, "repeated text becomes very small"
    assert m.gzip_kb(bytes(range(256)) * 4) > 0


def check_download_ms(m):
    assert round(m.download_ms(50, 1.6)) == 256
    assert round(m.download_ms(500, 1.6)) == 2560


def check_first_load(m):
    imports = {
        "widget": {"now": ["chat", "style"], "later": ["voice"]}, "chat": {"now": ["widget"], "later": []},
        "voice": {"now": ["livekit"], "later": []},
    }
    assert m.first_load("widget", imports) == {"widget", "chat", "style"}, "LiveKit must wait for the Call button"
