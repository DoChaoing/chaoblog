"""After Hexo generation: check static links, anchors, experiments and the feed."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1] / "public"
ORIGIN = "https://dochaoing.github.io"


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids, self.links = set(), []
        self.feed_cases = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if attrs.get("property") == "og:image":
            self.links.append(attrs["content"])
        for name in ("src", "href"):
            if attrs.get(name):
                self.links.append(attrs[name])
        if "data-case" in attrs:
            self.feed_cases.append(attrs["data-case"])


pages = {p.relative_to(ROOT).as_posix(): Page(p.read_text(encoding="utf-8"))
         for p in ROOT.rglob("*.html")}
feed = ElementTree.parse(ROOT / "atom.xml")
documents = dict(pages)
for entry in feed.findall("{*}entry"):
    url = entry.findtext("{*}id")
    body = Page(entry.findtext("{*}content"))
    for link in body.links:
        if link.startswith(ORIGIN):
            assert link.startswith(ORIGIN + "/"), (url, link)
        assert not link.startswith(("/", "#")), (url, link)
    documents["atom.xml#" + url] = body
errors = []
count = 0
for path, page in documents.items():
    for link in page.links:
        parsed = urlsplit(urljoin(f"{ORIGIN}/{path}", link))
        if parsed.hostname != "dochaoing.github.io":
            continue
        count += 1
        dest = unquote(parsed.path).lstrip("/")
        if (ROOT / dest).is_dir():
            dest += ("/" if dest and not dest.endswith("/") else "") + "index.html"
        if not (ROOT / dest).is_file():
            errors.append(f"{path}: missing {link}")
        elif parsed.fragment and dest in pages and unquote(parsed.fragment) not in pages[dest].ids:
            errors.append(f"{path}: missing anchor {link}")
assert not errors, "\n".join(errors[:30])
urls = {x.get("href") for x in feed.findall("{*}entry/{*}link")}
for entry in feed.findall("{*}entry"):
    content = entry.find("{*}content")
    assert content.get("type") == "html", entry.findtext("{*}id")
    if entry.findtext("{*}id").endswith("/lab/agent-steps/"):
        assert "observed.json\npython3" in content.text and "/agent-steps/#play" in content.text
        assert f"{ORIGIN}/lab/files/steps.py" in content.text
    if entry.findtext("{*}id").endswith("/notes/llm-comparison/"):
        for fragment in ("rebench", "chart-map", "chart-rank", "chart-cost", "chart-memory"):
            assert f"{ORIGIN}/notes/llm-comparison/#{fragment}" in content.text
        assert "<!-- rebench -->" not in content.text and "<!-- chart:" not in content.text
tracks = dict(agent="agent-steps", systems="retry-budget",
              retrieval="retrieval-evidence", inference="kv-budget")
for page in ("index.html", "lab/index.html"):
    assert pages[page].feed_cases == list(tracks)
for track, slug in tracks.items():
    assert pages[f"{track}/index.html"].feed_cases == [track]
    assert pages[f"lab/{slug}/index.html"].feed_cases == [track]
    assert f"{ORIGIN}/lab/{slug}/" in urls
for path in (ROOT.parent / "source/lab/files").iterdir():
    if path.is_file():
        assert path.read_bytes() == (ROOT / "lab/files" / path.name).read_bytes(), path
print(f"OK: {len(pages)} pages, {count} internal references, four interactive posts and Atom feed.")
