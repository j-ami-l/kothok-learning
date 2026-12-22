def check_same_text(m):
    assert m.same_text("\u09a1\u09bc", "\u09dc"), "ড + dot and the single letter ড় are the same"
    assert not m.same_text("দাম", "নাম")


def check_bangla_number(m):
    assert m.bangla_number("১,২৫০") == 1250 and m.bangla_number("60") == 60


def check_looks_like_bijoy(m):
    assert m.looks_like_bijoy("Avgvi †mvbvi evsjv", ["ABCDEF+SutonnyMJ"])
    assert not m.looks_like_bijoy("আমার সোনার বাংলা", ["SutonnyOMJ"]), "real Unicode text"
    assert not m.looks_like_bijoy("Hello", ["Arial"])
