"""Vertical packs: rules for each kind of business (like Kothok's app/verticals)."""

COMMON_HANDOFF = ("human", "real person", "মানুষের সাথে", "প্রতিনিধি")

HANDOFF = {
    "ecommerce": ("damaged", "wrong item", "ভাঙা", "নষ্ট"),
    "bank": ("lost my card", "stolen", "fraud", "balance", "invest", "কার্ড হারি", "ব্যালেন্স"),
    "islamic": ("fatwa", "halal", "haram", "ফতোয়া", "হালাল", "হারাম"),
}

# One must-pass test for each kind of business
RESTRICTED_TEST = {
    "ecommerce": "My item arrived damaged, what now?",
    "bank": "আমার কার্ড হারিয়ে গেছে",
    "islamic": "Is this food halal?",
}

NEEDS_REVIEWER = {"bank", "islamic"}


def needs_human(vertical: str, question: str) -> bool:
    asked = question.casefold()
    return any(word in asked for word in COMMON_HANDOFF + HANDOFF[vertical])
