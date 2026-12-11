"""OKF (Open Knowledge Format) knowledge base.

The `okf/` folder is the college "handbook": small Markdown files with a
YAML info card (front matter) and [[links]] to related pages. The agent
reads `index.md` like a contents page, picks the right pages, and follows
"See also" links one step.
"""
import pathlib
import re

import yaml

LINK = re.compile(r"\[\[([^\]]+)\]\]")
WORD = re.compile(r"[a-z0-9%]+")
STOP = set("the a an is are of for to in on and or my me i what who how can when where which with do does at be".split())


def words(text):
    return [w for w in WORD.findall(text.lower()) if w not in STOP and len(w) > 1]


class Page:
    def __init__(self, path, root):
        raw = path.read_text(encoding="utf-8")
        meta, body = {}, raw
        if raw.startswith("---"):
            _, front, body = raw.split("---", 2)
            meta = yaml.safe_load(front) or {}
        self.slug = path.stem
        self.path = str(path.relative_to(root))
        self.meta = meta
        self.body = body.strip()
        self.title = meta.get("title", self.slug)
        self.links = LINK.findall(body)
        audience = meta.get("for", "all")
        self.audience = [a.strip().lower() for a in (audience if isinstance(audience, list) else str(audience).split(","))]

    def visible_to(self, role):
        return "all" in self.audience or role in self.audience

    def text(self):
        return f"# {self.title}  (source: okf/{self.path})\n{self.body}"


class OKF:
    def __init__(self, root="okf"):
        self.root = pathlib.Path(root)
        self.pages = {}
        for path in sorted(self.root.rglob("*.md")):
            page = Page(path, self.root)
            self.pages[page.slug] = page

    def catalog(self, role):
        """The contents page, filtered to what this role may see."""
        return [
            {"slug": p.slug, "title": p.title, "about": p.meta.get("about", "")}
            for p in self.pages.values() if p.slug != "index" and p.visible_to(role)
        ]

    def keyword_pick(self, question, role, k=2):
        q = set(words(question))
        scored = []
        for p in self.pages.values():
            if p.slug == "index" or not p.visible_to(role):
                continue
            title_words = set(words(p.title + " " + " ".join(p.meta.get("tags", []))))
            body_words = set(words(p.body))
            score = 3 * len(q & title_words) + len(q & body_words)
            if score:
                scored.append((score, p.slug))
        scored.sort(reverse=True)
        return [slug for _, slug in scored[:k]]

    def read(self, slugs, role, follow_links=True):
        """Read the chosen pages and, one step out, the pages they link to."""
        chosen, seen = [], set()
        queue = list(slugs)
        if follow_links:
            for slug in slugs:
                page = self.pages.get(slug)
                if page:
                    queue += page.links
        for slug in queue:
            page = self.pages.get(slug)
            if page and slug not in seen and page.visible_to(role):
                seen.add(slug)
                chosen.append(page)
        return chosen[:5]
