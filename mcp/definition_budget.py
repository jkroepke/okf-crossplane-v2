"""Keep provider CRD definitions inside a response budget.

An Upjet CRD can be tens of thousands of tokens, most of it field
descriptions. When a definition is larger than the budget, the descriptions are
removed first. If that is not enough, nested objects below a depth are replaced
by a one-line placeholder, and the caller selects one of them with ``path``.
"""

from __future__ import annotations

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
