"""Canonical, inert HipHopplaya body markup from the observed public-content subset."""
from __future__ import annotations

from dataclasses import dataclass
from html import escape
from html.parser import HTMLParser
import re
from urllib.parse import urlsplit

from app.services.operations.safety import is_safe_business_url

_TAGS = frozenset("p div span br strong em b i u s ul ol li blockquote h1 h2 h3 h4 h5 h6 a img".split())
_VOID = {"br", "img"}
_DROP = {"script", "style", "iframe", "object", "embed", "audio", "video", "svg", "math", "form", "input"}
_GENERATED = {"view_popup_relative", "iframeContainer", "view_og_container"}
_MAX = 100_000


def playa_image_reference(url: str) -> str | None:
    if not is_safe_business_url(url):
        return None
    p = urlsplit(url)
    paths = {"hiphopplaya.com": r"/file/[0-9]+/[^/]+\.(?:png|jpe?g|gif|webp)",
             "cdn.mania.kr": r"/hiphopplaya/file/[0-9]+/[^/]+\.(?:png|jpe?g|gif|webp)"}
    pattern=paths.get(p.netloc)
    if (p.scheme=="https" and pattern and not p.query
            and re.fullmatch(pattern,p.path,re.I)
            and not re.search(r"%(?:2f|5c|2e)",p.path,re.I)):
        return url
    return None


@dataclass(frozen=True)
class PlayaMarkup:
    html: str
    images: tuple[str, ...]
    links: tuple[str, ...]
    omitted: bool


class _Body(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.stack: list[tuple[str, bool, bool]] = []
        self.images: list[str] = []
        self.links: list[str] = []
        self.omitted = False
        self.invalid = False

    def _cut(self):
        return any(drop for _, _, drop in self.stack)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if len(a) != len(attrs):
            self.invalid = True
        drop = self._cut() or tag in _DROP or bool(set((a.get("class") or "").split()) & _GENERATED)
        emit = tag in _TAGS and not drop
        allowed: dict[str, str] = {}
        if drop or tag not in _TAGS:
            self.omitted = True
        if emit and "style" in a and tag != "img":
            match = re.fullmatch(r"\s*text-align\s*:\s*(left|center|right|justify)\s*;?\s*", a["style"] or "", re.I)
            if match:
                allowed["style"] = "text-align: " + match[1].lower() + ";"
            else:
                self.omitted = True
        if emit and tag == "a":
            url = a.get("href")
            if url and is_safe_business_url(url):
                allowed["href"] = url
                self.links.append(url)
            else:
                emit = False
                self.omitted = True
        if emit and tag == "img":
            url = playa_image_reference(a.get("src") or "")
            if not url:
                emit = False
                self.omitted = True
            else:
                allowed["src"] = url
                self.images.append(url)
                if "alt" in a:
                    allowed["alt"] = (a.get("alt") or "")[:500]
                for attr in ("width","height"):
                    if (a.get(attr) or "").isdigit() and 0 < int(a[attr]) <= 4096:
                        allowed[attr] = a[attr]
        if emit:
            if any(k not in allowed for k in a):
                self.omitted = True
            self.parts.append("<" + tag + "".join(f' {k}="{escape(v,quote=True)}"' for k,v in allowed.items()) + ">")
        # HTML void elements excluded by the sanitizer must not swallow later text.
        if tag not in _VOID | {"input","hr","meta","link","area","base","col","param","source","track","wbr"}:
            self.stack.append((tag, emit, drop))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if self.stack and self.stack[-1][0] == tag:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in _VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            self.invalid = True
            return
        _, emit, _ = self.stack.pop()
        if emit:
            self.parts.append("</"+tag+">")

    def handle_data(self, data):
        if not self._cut():
            self.parts.append(escape(data,quote=True))

    def handle_comment(self, data):
        self.omitted = True

    def handle_decl(self, decl):
        self.invalid = True

    def handle_pi(self, data):
        self.invalid = True

    def unknown_decl(self, data):
        self.invalid = True


def sanitize_playa_markup(value: str) -> PlayaMarkup | None:
    if not isinstance(value,str) or not value.strip() or len(value) > _MAX:
        return None
    parser = _Body()
    try:
        parser.feed(value)
        parser.close()
    except (ValueError, OverflowError):
        return None
    if parser.invalid or parser.stack:
        return None
    result = "".join(parser.parts).strip()
    if not result or len(result) > _MAX:
        return None
    return PlayaMarkup(result, tuple(dict.fromkeys(parser.images)),
                       tuple(dict.fromkeys(parser.links)), parser.omitted)


def safe_playa_html(value: str) -> bool:
    result = sanitize_playa_markup(value)
    return bool(result and not result.omitted and result.html.startswith("<"))


def equivalent_playa_html(left: str, right: str) -> bool:
    a,b=sanitize_playa_markup(left),sanitize_playa_markup(right)
    return bool(a and b and not a.omitted and not b.omitted and a.html==b.html)


def comparable_playa_html(value: str) -> str:
    """The read page inserts a newline between paragraphs; never strip inline text."""
    return re.sub(r"</p>\r?\n[ \t]*(?=<p(?:>| ))", "</p>", value.strip())
