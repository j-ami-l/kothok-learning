def check_size_ok(m):
    assert m.size_ok(b"x") and m.size_ok(b"x" * m.MAX_BYTES)
    assert not m.size_ok(b"") and not m.size_ok(b"x" * (m.MAX_BYTES + 1))


def check_real_kind(m):
    assert m.real_kind("a.PDF", b"%PDF-1.7") == "pdf"
    assert m.real_kind("a.pdf", b"MZ virus") is None, "a program renamed to .pdf"
    assert m.real_kind("a.txt", "বাংলা".encode()) == "txt"
    assert m.real_kind("a.txt", b"\xff\xfe") is None
    assert m.real_kind("a.exe", b"MZ") is None


def check_storage_key(m):
    assert m.storage_key("w", "s", "price list.pdf") == "w/sources/s/price_list.pdf"
    assert m.storage_key("w", "s", "../../other/secret.pdf") == "w/sources/s/secret.pdf"
    assert m.storage_key("w", "s", "C:\\files\\a.txt") == "w/sources/s/a.txt"
    assert m.storage_key("w", "s", "..") == "w/sources/s/upload"
