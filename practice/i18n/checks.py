def check_flat_keys(m):
    assert m.flat_keys({"nav": {"home": "H", "more": {"x": "X"}}, "ok": "OK"}) == {"nav.home", "nav.more.x", "ok"}


def check_missing_translations(m):
    assert m.missing_translations({"a": "ক", "b": {"c": "খ"}}, {"a": "A", "z": "Z", "d": "D"}) == {"bn": ["d", "z"], "en": ["b.c"]}


def check_shown_list(m):
    assert m.shown_list([(1, ["old"]), (3, ["new"]), (2, ["late"])]) == ["new"]
    assert m.shown_list([]) == []
