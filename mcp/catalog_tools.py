"""Section-level catalog retrieval for agents with a small context window.

The upstream OKF tools return whole concepts. A concept in this catalog has a
median size of about 1,250 tokens, and more than a third of every body is
footnote definitions. The tools in this module split each concept at its
headings, rank the sections with BM25, and return one section at a time with
the citations removed unless the caller asks for them.
"""

from __future__ import annotations

import json
import math
import re
import threading
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

# A deliberately conservative estimate: prose is close to four characters per
# token, YAML and URLs are closer to three.
CHARS_PER_TOKEN = 3.5
DEFAULT_READ_TOKENS = 1500
MIN_READ_TOKENS = 200
MAX_READ_TOKENS = 8000
DEFAULT_SEARCH_LIMIT = 5
MAX_SEARCH_LIMIT = 10
MAX_SECTIONS_PER_CONCEPT = 2
SNIPPET_CHARS = 220

_BM25_K1 = 1.2
_BM25_B = 0.75
_TITLE_WEIGHT = 3
_HEADING_WEIGHT = 3
# Link-list sections repeat the vocabulary of their neighbours without
# answering a question, so they rank below sections with content.
_NAVIGATION_HEADINGS = frozenset({"relationships", "related", "see also"})
_NAVIGATION_PENALTY = 0.5

_HEADING = re.compile(r"^(#{1,2})\s+(.+?)\s*#*\s*$")
_FENCE = re.compile(r"^\s*(```|~~~)")
_FOOTNOTE_DEFINITION = re.compile(r"^\[\^([^\]]+)\]:\s*(.*)$")
_FOOTNOTE_REFERENCE = re.compile(r"\[\^([^\]]+)\]")
_WORD = re.compile(r"[A-Za-z0-9]+")
_CAMEL_PART = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|[0-9]+")
_STOPWORDS = frozenset(
    "a an and are as at be by can do does for from how i in is it my of on or "
    "that the this to what when where which with".split()
)


class CatalogToolError(ValueError):
    """A catalog request could not be answered."""


@dataclass(frozen=True)
class Section:
    path: str
    slug: str
    heading: str
    text: str
    footnote_ids: tuple[str, ...]

    @property
    def ref(self) -> str:
        return f"{self.path}#{self.slug}"


@dataclass
class Concept:
    path: str
    title: str
    description: str
    type: str
    feature_state: str
    tags: tuple[str, ...]
    sections: list[Section] = field(default_factory=list)
    footnotes: dict[str, str] = field(default_factory=dict)


def estimate_tokens(text: str) -> int:
    return math.ceil(len(text) / CHARS_PER_TOKEN)


def tokenize(text: str) -> list[str]:
    """Lowercase word tokens, with CamelCase identifiers also split in parts."""
    tokens: list[str] = []
    for word in _WORD.findall(text):
        parts = _CAMEL_PART.findall(word)
        candidates = [word, *parts] if len(parts) > 1 else [word]
        for candidate in candidates:
            token = _stem(candidate.lower())
            if token and token not in _STOPWORDS:
                tokens.append(token)
    return tokens


def _stem(token: str) -> str:
    if len(token) > 4 and token.endswith("ies"):
        return token[:-3] + "y"
    if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
        return token[:-1]
    return token


def _slugify(heading: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-") or "section"


def _normalize(value: str) -> str:
    return "".join(character for character in value.lower() if character.isalnum())


def split_sections(path: str, body: str) -> tuple[list[Section], dict[str, str]]:
    """Split a concept body at its level-one and level-two headings.

    Footnote definitions are removed from the section text and returned
    separately, keyed by footnote identifier.
    """
    footnotes: dict[str, str] = {}
    raw_sections: list[tuple[str, list[str]]] = [("", [])]
    parent = ""
    in_fence = False
    current_footnote: str | None = None

    for line in body.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            current_footnote = None
            raw_sections[-1][1].append(line)
            continue
        if in_fence:
            raw_sections[-1][1].append(line)
            continue
        definition = _FOOTNOTE_DEFINITION.match(line)
        if definition:
            current_footnote = definition.group(1)
            footnotes[current_footnote] = definition.group(2).strip()
            continue
        if current_footnote and line.startswith(("    ", "\t")) and line.strip():
            footnotes[current_footnote] += " " + line.strip()
            continue
        current_footnote = None
        heading = _HEADING.match(line)
        if heading:
            name = heading.group(2).strip()
            if len(heading.group(1)) == 1:
                parent = name
            elif parent:
                name = f"{parent} / {name}"
            raw_sections.append((name, []))
            continue
        raw_sections[-1][1].append(line)

    sections: list[Section] = []
    used_slugs: Counter[str] = Counter()
    for heading_text, lines in raw_sections:
        text = "\n".join(lines).strip()
        if not text:
            continue
        slug = _slugify(heading_text.rsplit(" / ", 1)[-1]) if heading_text else "intro"
        used_slugs[slug] += 1
        if used_slugs[slug] > 1:
            slug = f"{slug}-{used_slugs[slug]}"
        footnote_ids = tuple(dict.fromkeys(_FOOTNOTE_REFERENCE.findall(text)))
        sections.append(
            Section(path, slug, heading_text or "Introduction", text, footnote_ids)
        )
    return sections, footnotes


def strip_footnote_references(text: str) -> str:
    return _FOOTNOTE_REFERENCE.sub("", text)


def _string_list(value: object) -> tuple[str, ...]:
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except ValueError:
            return (value,)
    if isinstance(value, Iterable):
        return tuple(str(item) for item in value)
    return ()


def _frontmatter(value: object) -> dict[str, Any]:
    if isinstance(value, dict):
        return {str(key): item for key, item in value.items()}
    if isinstance(value, str) and value:
        try:
            parsed = json.loads(value)
        except ValueError:
            return {}
        if isinstance(parsed, dict):
            return parsed
    return {}


class CatalogTools:
    """Ranked section search and budgeted section reads over catalog rows.

    ``load_rows`` returns one mapping per concept with the keys ``path``,
    ``title``, ``description``, ``type``, ``tags``, ``frontmatter`` and
    ``body``. The rows are indexed once, and again whenever ``version`` returns
    a different value, which is how a refreshed catalog is picked up.
    """

    def __init__(
        self,
        load_rows: Callable[[], list[dict[str, Any]]],
        version: Callable[[], object] | None = None,
    ) -> None:
        self._load_rows = load_rows
        self._version = version
        self._indexed_version: object = None
        self._lock = threading.Lock()
        self._concepts: dict[str, Concept] | None = None
        self._sections: list[Section] = []
        self._term_frequencies: list[Counter[str]] = []
        self._lengths: list[int] = []
        self._document_frequency: Counter[str] = Counter()
        self._average_length = 0.0

    # ---- index ---------------------------------------------------------------

    def _index(self) -> dict[str, Concept]:
        version = self._version() if self._version else None
        with self._lock:
            if self._concepts is None or version != self._indexed_version:
                self._build()
                self._indexed_version = version
            assert self._concepts is not None
            return self._concepts

    def _build(self) -> None:
        concepts: dict[str, Concept] = {}
        self._sections = []
        self._term_frequencies = []
        self._lengths = []
        self._document_frequency = Counter()
        self._average_length = 0.0
        for row in self._load_rows():
            path = str(row["path"])
            frontmatter = _frontmatter(row.get("frontmatter"))
            concept = Concept(
                path=path,
                title=str(row.get("title") or path),
                description=str(row.get("description") or ""),
                type=str(row.get("type") or ""),
                feature_state=str(frontmatter.get("feature_state") or ""),
                tags=_string_list(row.get("tags")),
            )
            concept.sections, concept.footnotes = split_sections(
                path, str(row.get("body") or "")
            )
            concepts[path] = concept

        for concept in concepts.values():
            shared = (
                tokenize(concept.title) * _TITLE_WEIGHT
                + tokenize(concept.description)
                + tokenize(" ".join(concept.tags))
                + tokenize(concept.path.removesuffix(".md"))
            )
            for section in concept.sections:
                terms = Counter(
                    shared
                    + tokenize(section.heading) * _HEADING_WEIGHT
                    + tokenize(strip_footnote_references(section.text))
                )
                self._sections.append(section)
                self._term_frequencies.append(terms)
                self._lengths.append(sum(terms.values()))
                self._document_frequency.update(terms.keys())
        if self._lengths:
            self._average_length = sum(self._lengths) / len(self._lengths)
        self._concepts = concepts

    # ---- search --------------------------------------------------------------

    def search(self, query: str, limit: int = DEFAULT_SEARCH_LIMIT) -> str:
        concepts = self._index()
        limit = max(1, min(int(limit), MAX_SEARCH_LIMIT))
        terms = list(dict.fromkeys(tokenize(query)))
        if not terms:
            raise CatalogToolError("query must contain at least one search word")

        total = len(self._sections)
        scored: list[tuple[float, int]] = []
        for index, frequencies in enumerate(self._term_frequencies):
            score = 0.0
            for term in terms:
                frequency = frequencies.get(term, 0)
                if not frequency:
                    continue
                matching = self._document_frequency[term]
                idf = math.log(1 + (total - matching + 0.5) / (matching + 0.5))
                normalized_length = (
                    1
                    - _BM25_B
                    + _BM25_B * (self._lengths[index] / self._average_length)
                )
                score += (
                    idf
                    * frequency
                    * (_BM25_K1 + 1)
                    / (frequency + _BM25_K1 * normalized_length)
                )
            if self._sections[index].heading.lower() in _NAVIGATION_HEADINGS:
                score *= _NAVIGATION_PENALTY
            if score > 0:
                scored.append((score, index))
        scored.sort(key=lambda item: (-item[0], self._sections[item[1]].ref))

        lines: list[str] = []
        per_concept: Counter[str] = Counter()
        for _, index in scored:
            section = self._sections[index]
            if per_concept[section.path] >= MAX_SECTIONS_PER_CONCEPT:
                continue
            per_concept[section.path] += 1
            concept = concepts[section.path]
            text = strip_footnote_references(section.text)
            lines.append(
                f"{len(lines) + 1}. {section.ref} | {concept.title} > "
                f"{section.heading} (~{estimate_tokens(text)} tokens)\n"
                f"   {_snippet(text, terms)}"
            )
            if len(lines) == limit:
                break
        if not lines:
            return (
                f"No section matches {query!r}. Retry with fewer or different "
                "keywords, for example an API kind or a function name."
            )
        lines.append("Read a result with crossplane_read(ref).")
        return "\n".join(lines)

    # ---- read ----------------------------------------------------------------

    def read(
        self,
        ref: str,
        max_tokens: int = DEFAULT_READ_TOKENS,
        include_sources: bool = False,
    ) -> str:
        concepts = self._index()
        path, _, slug = ref.strip().partition("#")
        concept = concepts[self._resolve(concepts, path)]
        budget = int(
            max(MIN_READ_TOKENS, min(int(max_tokens), MAX_READ_TOKENS))
            * CHARS_PER_TOKEN
        )

        header = f"# {concept.title} ({concept.path})"
        facts = [
            f"{label}: {value}"
            for label, value in (
                ("type", concept.type),
                ("feature state", concept.feature_state),
            )
            if value
        ]
        parts = [header]
        if facts:
            parts.append(" | ".join(facts))
        if concept.description:
            parts.append(concept.description)

        if slug:
            selected = [self._section(concept, slug)]
        else:
            selected = list(concept.sections)
        if not selected:
            return "\n\n".join(parts)

        blocks = [
            self._render(section, concept, include_sources) for section in selected
        ]
        used = sum(len(part) + 2 for part in parts)
        if slug or used + sum(len(block) + 2 for block in blocks) > budget:
            # Some sections will be left out: keep room for the list of them.
            used += len(self._others(concept, set())) + 2

        shown: set[str] = set()
        for section, block in zip(selected, blocks, strict=True):
            if used + len(block) > budget:
                if shown:
                    break
                block = _truncate(block, budget - used)
            parts.append(block)
            used += len(block) + 2
            shown.add(section.slug)

        others = self._others(concept, shown)
        if others:
            parts.append(others)
        return "\n\n".join(parts)

    @staticmethod
    def _others(concept: Concept, shown: set[str]) -> str:
        others = [
            f"{section.slug} (~{estimate_tokens(strip_footnote_references(section.text))})"
            for section in concept.sections
            if section.slug not in shown
        ]
        if not others:
            return ""
        return f'Other sections, read with "{concept.path}#<name>": ' + ", ".join(
            others
        )

    def _render(self, section: Section, concept: Concept, include_sources: bool) -> str:
        if not include_sources:
            body = strip_footnote_references(section.text)
            return f"## {section.heading} [#{section.slug}]\n\n{body}"
        sources = [
            f"[^{identifier}]: {concept.footnotes[identifier]}"
            for identifier in section.footnote_ids
            if identifier in concept.footnotes
        ]
        block = f"## {section.heading} [#{section.slug}]\n\n{section.text}"
        if sources:
            block += "\n\n" + "\n".join(sources)
        return block

    @staticmethod
    def _section(concept: Concept, slug: str) -> Section:
        wanted = _slugify(slug)
        for section in concept.sections:
            if section.slug == wanted or _slugify(section.heading) == wanted:
                return section
        available = ", ".join(section.slug for section in concept.sections)
        raise CatalogToolError(
            f"{concept.path} has no section {slug!r}. Available: {available}"
        )

    @staticmethod
    def _resolve(concepts: dict[str, Concept], reference: str) -> str:
        reference = reference.strip().lstrip("/")
        if reference in concepts:
            return reference
        if f"{reference}.md" in concepts:
            return f"{reference}.md"
        key = _normalize(reference.removesuffix(".md"))
        if not key:
            raise CatalogToolError("ref must name a concept path")
        for pick in (
            lambda concept: concept.path.rsplit("/", 1)[-1].removesuffix(".md"),
            lambda concept: concept.title,
        ):
            matches = sorted(
                concept.path
                for concept in concepts.values()
                if _normalize(pick(concept)) == key
            )
            if len(matches) == 1:
                return matches[0]
            if matches:
                raise CatalogToolError(
                    f"{reference!r} is ambiguous: {', '.join(matches)}"
                )
        raise CatalogToolError(
            f"No concept {reference!r}. Find the path with crossplane_search."
        )


def _snippet(text: str, terms: list[str]) -> str:
    """The paragraph that mentions the most query terms, cut to one line."""
    wanted = set(terms)
    paragraphs: list[str] = []
    current: list[str] = []
    in_fence = False
    for line in text.splitlines():
        if _FENCE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if line.strip():
            current.append(line.strip())
        elif current:
            paragraphs.append(" ".join(current))
            current = []
    if current:
        paragraphs.append(" ".join(current))

    best = ""
    best_score = -1
    for paragraph in paragraphs:
        score = len(wanted.intersection(tokenize(paragraph)))
        if score > best_score:
            best, best_score = paragraph, score
    snippet = re.sub(r"\s+", " ", best)
    if len(snippet) > SNIPPET_CHARS:
        snippet = snippet[: SNIPPET_CHARS - 3].rsplit(" ", 1)[0] + "..."
    return snippet


def _truncate(block: str, budget: int) -> str:
    notice = (
        "\n\n[Truncated: about {} more tokens. Raise max_tokens to read the "
        "rest of this section.]"
    )
    budget = max(budget - len(notice) - 4, 0)
    if len(block) <= budget:
        return block
    cut = block.rfind("\n\n", 0, budget)
    if cut < budget // 2:
        cut = block.rfind("\n", 0, budget)
    if cut < budget // 2:
        cut = budget
    return block[:cut].rstrip() + notice.format(estimate_tokens(block[cut:]))
