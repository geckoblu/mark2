"""In-memory rendering API."""

from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Sequence

from markdown_it import MarkdownIt
from markdown_it.token import Token
from markdown_it.utils import EnvType, OptionsDict

from mark2.main import set_plugins
from mark2.renderer.html import format_document
from mark2.renderer.rendererhtml import RendererHTML


@dataclass
class HTMLDocument:
    """A rendered HTML document and its headings in document order."""

    html: str
    headings: list[tuple[int, str, str]]


class _MemoryHTMLRenderer(RendererHTML):
    def render(self, tokens: Sequence[Token], options: OptionsDict, env: EnvType) -> str:
        return format_document(super().render(tokens, options, env), env)


class _OutlineParser(HTMLParser):
    """Extract the actual visible heading text and IDs from the rendered HTML."""

    def __init__(self) -> None:
        super().__init__()
        self.headings: list[tuple[int, str, str]] = []
        self.level = 0
        self.fragment = ""
        self.title: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.level = int(tag[1])
            self.fragment = dict(attrs).get("id") or ""
            self.title = []
        elif tag == "img" and self.level:
            self.title.append(dict(attrs).get("alt") or "")

    def handle_data(self, data: str) -> None:
        if self.level:
            self.title.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self.level and tag == f"h{self.level}":
            self.headings.append((self.level, "".join(self.title).strip(), self.fragment))
            self.level = 0


def render_html(markdown: str) -> HTMLDocument:
    """Render Markdown to HTML and extract (level, title, ID) headings.

    The HTML uses the same plugins and default stylesheet as the CLI's HTML
    output to stdout. Raw HTML headings without an ID have an empty ID.
    """
    parser = MarkdownIt("commonmark", renderer_cls=_MemoryHTMLRenderer)
    set_plugins(parser, output_format="html")
    html = parser.render(markdown, env={"output_filename": "-"})
    outline = _OutlineParser()
    outline.feed(html)
    outline.close()
    return HTMLDocument(html, outline.headings)
