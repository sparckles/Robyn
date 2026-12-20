"""Check the published HTML surface of a local production build without JavaScript."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[2] / "docs_src"
HOST = "https://robyn.tech"


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.canonical = []
        self.links = set()
        self.lang = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "html":
            self.lang = values.get("lang")
        if tag == "link" and values.get("rel") == "canonical":
            self.canonical.append(values["href"])
        if tag == "meta" and values.get("name") == "robots":
            assert "noindex" not in values["content"]
        if tag in ("a", "link") and values.get("href"):
            url = urlsplit(values["href"])
            if url.hostname in (None, "robyn.tech") and url.path.startswith("/documentation/"):
                self.links.add(url.path.rstrip("/"))


if __name__ == "__main__":
    xml = ElementTree.parse(SITE / "public/sitemap.xml")
    routes = {node.text.removeprefix(HOST).rstrip("/") for node in xml.iterfind(".//{*}loc")}
    assert {"/documentation/en", "/documentation/zh", "/documentation/en/framework_performance_comparison"} <= routes
    for route in sorted(routes):
        assert not route.startswith("/zh/"), route
        file = SITE / ".next/server/pages" / f"en{route}.html"
        page = Page(file.read_text())
        assert page.canonical == [HOST + (route or "/")], (route, page.canonical)
        assert page.lang == ("zh" if route.startswith("/documentation/zh") else "en"), route
        assert not page.links - routes, (route, page.links - routes)
    print(f"PASS {len(routes)} sitemap destinations, canonical URLs, languages and documentation links")
