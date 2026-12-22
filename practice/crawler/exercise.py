"""Lesson 18: visit a website without being tricked."""

import ipaddress
from collections.abc import Callable
from urllib.parse import urljoin, urlsplit


def same_site(start_url: str, link: str) -> str | None:
    """Return the full link without its #part if it is http(s) on the same host, else None.

    `link` may be short, like "/prices".
    """
    raise NotImplementedError


def safe_address(ip: str) -> bool:
    """Only public internet addresses are safe. Refuse 127.0.0.1, 10.x, 192.168.x, 169.254.x, ::1 ...

    The standard `ipaddress` module knows them all.
    """
    raise NotImplementedError


def follow(url: str, resolve: Callable[[str], list[str]], fetch: Callable[[str], tuple[int, str]], limit: int = 5) -> str:
    """Fetch a page and follow redirects. Return the page text.

    `resolve(host)` gives the host's IP addresses. `fetch(url)` gives (status, text),
    or (302, next url). Check EVERY address of EVERY step before fetching.
    Raise PermissionError for an unsafe address, and RuntimeError after `limit` redirects.
    """
    raise NotImplementedError
