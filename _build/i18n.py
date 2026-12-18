"""The English pages: the French ones, their texts swapped through en.json.

A text is a "unit": the inside of the first element, going down, that holds text of its own
(a paragraph with its <strong> and links, a title, a button's label...). Its key is that
inside, its spaces collapsed. Attributes read out or shown (alt, title, aria-label, the
stage's data-name / data-more, the meta descriptions) are keyed by their value.
"""
import html
import json
import os
import re
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source",
        "track", "wbr"}
SKIP = {"script", "style", "svg", "noscript"}
BLOCKS = re.compile(r"<(p|div|li|ul|ol|h[1-6]|section|figure)\b")
NEWTAB_FR = '<span class="sr-only"> (nouvel onglet)</span>'
NEWTAB_EN = '<span class="sr-only"> (opens in a new tab)</span>'
ATTRS = re.compile(r'\b(alt|title|aria-label|aria-roledescription|placeholder|data-name|data-more|'
                   r'data-label|content)="([^"]*)"')


class Node:
    __slots__ = ("tag", "start", "inner_start", "inner_end", "children", "text")

    def __init__(self, tag, start, inner_start):
        self.tag, self.start, self.inner_start = tag, start, inner_start
        self.inner_end = inner_start
        self.children, self.text = [], False


class Tree(HTMLParser):
    def __init__(self, src):
        super().__init__(convert_charrefs=False)
        self.src = src
        self.lines = [0]
        for m in re.finditer("\n", src):
            self.lines.append(m.end())
        self.root = Node("#root", 0, 0)
        self.stack = [self.root]
        self.feed(src)
        self.close()

    def at(self):
        line, col = self.getpos()
        return self.lines[line - 1] + col

    def handle_starttag(self, tag, attrs):
        p = self.at()
        n = Node(tag, p, p + len(self.get_starttag_text()))
        self.stack[-1].children.append(n)
        if tag not in VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        p = self.at()
        n = Node(tag, p, p + len(self.get_starttag_text()))
        self.stack[-1].children.append(n)

    def handle_endtag(self, tag):
        p = self.at()
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                for n in self.stack[i:]:
                    n.inner_end = p
                del self.stack[i:]
                return

    def handle_data(self, d):
        if d.strip():
            self.stack[-1].text = True

    def handle_entityref(self, name):
        if name != "nbsp":
            self.stack[-1].text = True

    def handle_charref(self, name):
        self.stack[-1].text = True


def norm(s):
    return re.sub(r"\s+", " ", s.replace(NEWTAB_FR, "{NT}")).strip()


def units(src):
    """(start, end, key) of every text unit of a page, in order."""
    out = []

    def walk(n):
        for c in n.children:
            if c.tag in SKIP:
                continue
            if c.text:
                k = norm(src[c.inner_start:c.inner_end])
                # only placeholders filled in later (the language links): nothing to translate
                if re.sub(r"<[^>]+>|@@[A-Z_]+@@|\s", "", k):
                    out.append((c.inner_start, c.inner_end, k))
            else:
                walk(c)
    walk(Tree(src).root)
    return out


def wordy(v):
    """An attribute value that reads as words (not a URL, a number, a colour or a placeholder)."""
    v = html.unescape(v).strip()
    if not v or "@@" in v or v.startswith(("http", "#", "/", "img/", "video/", "width=")):
        return False
    return bool(re.search(r"[A-Za-zÀ-ÿ]{2,}", v))


def keys(src):
    ks = [k for _, _, k in units(src)]
    for m in ATTRS.finditer(strip_scripts(src)):
        if wordy(m.group(2)):
            ks.append(norm(m.group(2)))
    return ks


def strip_scripts(src):
    return re.sub(r"<script\b.*?</script>", lambda m: " " * len(m.group(0)), src, flags=re.S)


def load(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def translate(src, table, missing):
    """The page with its units and attributes in English; unknown keys stay and are noted."""
    parts, last = [], 0
    for a, b, k in units(src):
        en = table.get(k)
        if en is None:
            missing.add(k)
            continue
        parts.append(src[last:a])
        parts.append(en.replace("{NT}", NEWTAB_EN))
        last = b
    parts.append(src[last:])
    out = "".join(parts)

    def attr(m):
        v = m.group(2)
        if not wordy(v):
            return m.group(0)
        en = table.get(norm(v))
        if en is None:
            missing.add(norm(v))
            return m.group(0)
        return f'{m.group(1)}="{en}"'
    # attributes outside the scripts only
    pieces = re.split(r"(<script\b.*?</script>)", out, flags=re.S)
    return "".join(p if p.startswith("<script") else ATTRS.sub(attr, p) for p in pieces)
