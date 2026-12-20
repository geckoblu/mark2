"""Markdown-it-py plugin to introduce <sub> markup using ~subscript~."""

from collections.abc import Sequence
import re

from markdown_it import MarkdownIt
from markdown_it.renderer import RendererProtocol
from markdown_it.rules_inline import StateInline
from markdown_it.token import Token
from markdown_it.utils import EnvType, OptionsDict

__all__ = ["sub_plugin"]

UNESCAPE_RE = re.compile(r'\\([ \!"#$%&\'()*+,./:;<=>?@\[\]^_`{|}~-])')


def _subscript(state: StateInline, silent: bool = False) -> bool:
    start = state.pos
    max_pos = state.posMax

    if state.src[start : start + 1] != "~" or silent:
        return False

    if start + 2 >= max_pos:
        return False

    state.pos = start + 1
    while state.pos < max_pos and state.src[state.pos : state.pos + 1] != "~":
        state.md.inline.skipToken(state)

    if state.pos >= max_pos or start + 1 == state.pos:
        state.pos = start
        return False

    content = state.src[start + 1 : state.pos]
    if re.search(r"(^|[^\\])(\\\\)*\s", content):
        state.pos = start
        return False

    state.posMax = state.pos
    state.pos = start + 1

    token_open = state.push("sub_open", "sub", 1)
    token_open.markup = "~"

    token_text = state.push("text", "", 0)
    token_text.content = UNESCAPE_RE.sub(r"\1", content)

    token_close = state.push("sub_close", "sub", -1)
    token_close.markup = "~"

    state.pos = state.posMax + 1
    state.posMax = max_pos
    return True


def sub_open(
    renderer: RendererProtocol,
    tokens: Sequence[Token],
    idx: int,
    options: OptionsDict,
    env: EnvType,
) -> str:
    return "<sub>"


def sub_close(
    renderer: RendererProtocol,
    tokens: Sequence[Token],
    idx: int,
    options: OptionsDict,
    env: EnvType,
) -> str:
    return "</sub>"


def sub_plugin(md: MarkdownIt) -> None:
    md.inline.ruler.after("emphasis", "sub", _subscript)
    md.add_render_rule("sub_open", sub_open)
    md.add_render_rule("sub_close", sub_close)
