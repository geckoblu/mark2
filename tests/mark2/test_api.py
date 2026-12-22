"""Tests for the in-memory rendering API."""

import io
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from threading import Barrier

from markdown_it import MarkdownIt

from mark2.api import render_html
from mark2.main import set_plugins
from mark2.renderer.html import HTMLRenderer


def test_html_and_headings_match_cli_output():
    """Keep the CLI's HTML while returning its actual heading text and IDs."""
    markdown = (
        "---\ntitle: Demo\n---\n\n"
        "# Hi *there* ![diagram](a.png) &amp; {role}`world`\n\n"
        "## Hi\n\n# Hi\n\n"
        "::: warning\n### Inside\n:::\n\n"
        '<h2 id="raw">Raw <em>HTML</em></h2>\n\n'
        "<h3>No ID</h3>\n\n"
        "A footnote.[^1]\n\n[^1]: Note\n"
    )
    cli = MarkdownIt("commonmark", renderer_cls=HTMLRenderer)
    set_plugins(cli, output_format="html")
    output = io.StringIO()
    with redirect_stdout(output):
        cli.render(markdown, env={"output_filename": "-"})

    captured = io.StringIO()
    with redirect_stdout(captured):
        document = render_html(markdown)

    assert captured.getvalue() == ""
    assert document.html == output.getvalue()
    assert document.headings == [
        (1, "Hi there diagram & world", "toc_id_1"),
        (2, "Hi", "toc_id_2"),
        (1, "Hi", "toc_id_3"),
        (3, "Inside", "toc_id_4"),
        (2, "Raw HTML", "raw"),
        (3, "No ID", ""),
    ]


def test_documents_are_independent():
    """Repeated calls must not retain headings or front matter."""
    first = render_html("---\ntitle: First\n---\n\n# First\n")
    second = render_html("# Second\n")

    assert first.headings == [(1, "First", "toc_id_1")]
    assert second.headings == [(1, "Second", "toc_id_1")]
    assert "<title>-</title>" in second.html


def test_concurrent_documents_are_independent():
    """Concurrent parsers must not share plugin or document state."""
    sources = [
        f"---\ntitle: {i}\n---\n\n# Heading {i}\n\n"
        f"::: note{i}\n## Nested {i}\n:::\n\nText.[^a]\n\n[^a]: Note {i}\n"
        for i in range(4)
    ]
    expected = [render_html(source) for source in sources]
    barrier = Barrier(len(sources))

    def render(source):
        barrier.wait(timeout=10)
        return render_html(source)

    with ThreadPoolExecutor(max_workers=len(sources)) as executor:
        assert list(executor.map(render, sources)) == expected
