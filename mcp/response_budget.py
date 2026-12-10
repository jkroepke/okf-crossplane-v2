"""Keep provider tool responses inside a budget.

An Upjet CRD can be tens of thousands of tokens, most of it field
descriptions. When a definition is larger than the budget, the descriptions are
removed first. If that is not enough, nested objects below a depth are replaced
by a one-line placeholder, and the caller selects one of them with ``path``.

A Terraform resource page is cut at its headings: the caller gets the leading
sections that fit and the names of the rest, and selects one with ``section``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

import yaml

_MAX_DEPTH = 24
_MIN_DEPTH = 1


def fit_definition(definition_yaml: str, max_chars: int) -> tuple[str, str | None]:
    """Return a definition of at most ``max_chars`` and a note on what was cut.

    The note is ``None`` when the definition is returned unchanged.
    """
    if max_chars <= 0 or len(definition_yaml) <= max_chars:
        return definition_yaml, None
    document = yaml.safe_load(definition_yaml)
    if not isinstance(document, (dict, list)):
        return definition_yaml, None

    without_descriptions = _drop_descriptions(document, in_properties=False)
    reduced = _dump(without_descriptions)
    if len(reduced) <= max_chars:
        return reduced, (
            "Field descriptions were omitted to fit the response budget. "
            "Select a smaller subtree with `path` to read them."
        )

    for depth in range(_MAX_DEPTH, _MIN_DEPTH - 1, -1):
        reduced = _dump(_collapse(without_descriptions, depth))
        if len(reduced) <= max_chars:
            break
    return reduced, (
        "Field descriptions were omitted and nested objects below depth "
        f"{depth} were collapsed to fit the response budget. Select a "
        "collapsed subtree with `path`, for example "
        "`.spec.versions[0].schema.openAPIV3Schema.properties.spec"
        ".properties.forProvider`."
    )


def _dump(value: object) -> str:
    return yaml.safe_dump(value, sort_keys=False)


def _drop_descriptions(value: object, in_properties: bool) -> object:
    """Remove schema descriptions, but keep a property that is named so."""
    if isinstance(value, list):
        return [_drop_descriptions(item, in_properties=False) for item in value]
    if not isinstance(value, dict):
        return value
    result: dict[Any, object] = {}
    for key, item in value.items():
        if key == "description" and isinstance(item, str) and not in_properties:
            continue
        result[key] = _drop_descriptions(item, in_properties=key == "properties")
    return result


def _collapse(value: object, depth: int) -> object:
    if isinstance(value, dict):
        if depth == 0:
            return f"<collapsed: {len(value)} keys>"
        return {key: _collapse(item, depth - 1) for key, item in value.items()}
    if isinstance(value, list):
        if depth == 0:
            return f"<collapsed: {len(value)} items>"
        return [_collapse(item, depth - 1) for item in value]
    return value


_DOCUMENT_HEADING = re.compile(r"^(#{2,3})\s+(.+?)\s*#*\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")


class DocumentSectionNotFound(ValueError):
    """The requested section is not a heading of the document."""


@dataclass(frozen=True)
class DocumentSection:
    name: str
    level: int
    start: int
    end: int


def document_sections(content: str) -> list[DocumentSection]:
    """Level-two and level-three headings with the text each one covers.

    A level-two section includes its level-three subsections, which are named
    ``Parent > Child``.
    """
    headings: list[tuple[int, str, int]] = []
    offset = 0
    in_fence = False
    for line in content.splitlines(keepends=True):
        if _FENCE.match(line):
            in_fence = not in_fence
        elif not in_fence:
            heading = _DOCUMENT_HEADING.match(line.rstrip("\r\n"))
            if heading:
                headings.append((len(heading.group(1)), heading.group(2), offset))
        offset += len(line)

    sections: list[DocumentSection] = []
    parent = ""
    for index, (level, name, start) in enumerate(headings):
        end = next(
            (
                later_start
                for later_level, _, later_start in headings[index + 1 :]
                if later_level <= level
            ),
            len(content),
        )
        if level == 2:
            parent = name
        elif parent:
            name = f"{parent} > {name}"
        sections.append(DocumentSection(name, level, start, end))
    return sections


def fit_document(
    content: str, max_chars: int, section: str | None = None
) -> tuple[str, dict[str, Any]]:
    """Return the document, or one section of it, within ``max_chars``.

    The second value holds the response fields that describe what was cut; it
    is empty when the whole document is returned.
    """
    sections = document_sections(content)
    if section is not None and section.strip():
        selected = _find_section(sections, section)
        text = content[selected.start : selected.end].rstrip() + "\n"
        notes: dict[str, Any] = {"content_section": selected.name}
        if max_chars > 0 and len(text) > max_chars:
            children = [
                item
                for item in sections
                if item.level == 3 and item.name.startswith(f"{selected.name} > ")
            ]
            text = text[:max_chars].rsplit("\n", 1)[0] + "\n"
            notes["content_reduced"] = (
                "This section was cut at the response budget."
                + (" Select one of its subsections with `section`." if children else "")
            )
            if children:
                notes["content_sections"] = _outline(children)
        return text, notes

    if max_chars <= 0 or len(content) <= max_chars:
        return content, {}
    top_level = [item for item in sections if item.level == 2]
    end = top_level[0].start if top_level else 0
    for item in top_level:
        if item.end > max_chars:
            break
        end = item.end
    if end == 0:
        end = content.rfind("\n", 0, max_chars) + 1 or max_chars
    listed = [
        item
        for item in sections
        if item.level == 2
        or any(
            parent.end - parent.start > max_chars
            and item.name.startswith(f"{parent.name} > ")
            for parent in top_level
        )
    ]
    return content[:end].rstrip() + "\n", {
        "content_reduced": (
            "The document was cut at the response budget after the sections "
            "that fit. Read another section by passing its name as `section`."
        ),
        "content_sections": _outline(listed),
    }


def _outline(sections: list[DocumentSection]) -> list[dict[str, Any]]:
    return [{"name": item.name, "chars": item.end - item.start} for item in sections]


def _normalize(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", name.lower()).strip()


def _find_section(sections: list[DocumentSection], wanted: str) -> DocumentSection:
    key = _normalize(wanted)
    for item in sections:
        if _normalize(item.name) == key:
            return item
    for item in sections:
        if _normalize(item.name.rsplit(" > ", 1)[-1]) == key:
            return item
    available = ", ".join(item.name for item in sections if item.level == 2)
    raise DocumentSectionNotFound(
        f"The document has no section {wanted!r}. Available: {available}"
    )
