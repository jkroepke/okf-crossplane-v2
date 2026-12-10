from __future__ import annotations

import sys
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from catalog_tools import (
    CatalogToolError,
    CatalogTools,
    estimate_tokens,
    split_sections,
    tokenize,
)

USAGE_BODY = """
# Overview

`Usage` blocks deletion of the resource in `spec.of` while it is in use.[^usage-api]

# Behavior

Deletion protection applies to the used resource only.[^usage-api][^usage-test]

```yaml
# Not a heading
kind: Usage
```

## Replay

A blocked deletion is replayed when `replayDeletion` is set.[^usage-test]

# Relationships

See [Composition](composition.md) for deletion ordering and Usage.

[^usage-api]: [Usage API](https://example.com/usage.yaml#L1-L9)
[^usage-test]: [Usage test](https://example.com/usage_test.go#L10-L20)
"""

ROWS: list[dict[str, Any]] = [
    {
        "path": "core/usages.md",
        "type": "api",
        "title": "Usage and ClusterUsage",
        "description": "Protect a resource from deletion while it is used.",
        "tags": ["crossplane", "core"],
        "frontmatter": '{"feature_state": "Beta"}',
        "body": USAGE_BODY,
    },
    {
        "path": "core/composition.md",
        "type": "api",
        "title": "Composition",
        "description": "An ordered Function pipeline for an XR type.",
        "tags": '["crossplane", "core"]',
        "frontmatter": "{}",
        "body": "\n# Overview\n\nA Composition runs a pipeline of Functions.\n\n"
        "# Pipeline\n\n" + "Each step calls one Function with its input. " * 120,
    },
    {
        "path": "core/managed-resource-activation-policy.md",
        "type": "api",
        "title": "ManagedResourceActivationPolicy",
        "description": "Activates ManagedResourceDefinitions by pattern.",
        "tags": [],
        "frontmatter": None,
        "body": "\n# Overview\n\nAn MRAP activates matching definitions.\n",
    },
]


def tools() -> CatalogTools:
    return CatalogTools(lambda: [dict(row) for row in ROWS])


class SplitSectionsTest(unittest.TestCase):
    def test_splits_at_headings_and_extracts_footnotes(self) -> None:
        sections, footnotes = split_sections("core/usages.md", USAGE_BODY)

        self.assertEqual(
            [section.slug for section in sections],
            ["overview", "behavior", "replay", "relationships"],
        )
        self.assertEqual(sections[2].heading, "Behavior / Replay")
        self.assertEqual(set(footnotes), {"usage-api", "usage-test"})
        self.assertNotIn("[^usage-api]:", sections[-1].text)
        self.assertEqual(sections[1].footnote_ids, ("usage-api", "usage-test"))

    def test_heading_inside_code_fence_is_not_a_section(self) -> None:
        sections, _ = split_sections("core/usages.md", USAGE_BODY)

        self.assertIn("# Not a heading", sections[1].text)

    def test_duplicate_headings_get_distinct_slugs(self) -> None:
        sections, _ = split_sections("a.md", "# Example\n\none\n\n# Example\n\ntwo\n")

        self.assertEqual(
            [section.slug for section in sections], ["example", "example-2"]
        )


class TokenizeTest(unittest.TestCase):
    def test_camel_case_is_searchable_by_part_and_as_a_whole(self) -> None:
        tokens = tokenize("ManagedResourceActivationPolicy")

        self.assertIn("managedresourceactivationpolicy", tokens)
        self.assertIn("activation", tokens)
        self.assertIn("policy", tokens)

    def test_stopwords_are_dropped_and_plurals_are_folded(self) -> None:
        self.assertEqual(tokenize("How do I read the Usages?"), ["read", "usage"])


class SearchTest(unittest.TestCase):
    def test_natural_language_question_ranks_the_matching_section_first(self) -> None:
        result = tools().search("How do I protect a resource from deletion?")

        self.assertTrue(result.startswith("1. core/usages.md#"))
        self.assertIn("crossplane_read", result)

    def test_camel_case_kind_matches_spaced_words(self) -> None:
        result = tools().search("managed resource activation policy")

        self.assertIn("1. core/managed-resource-activation-policy.md#overview", result)

    def test_navigation_sections_rank_below_content(self) -> None:
        lines = tools().search("usage deletion", limit=10).splitlines()
        refs = [line.split(" ", 2)[1] for line in lines if line[0].isdigit()]

        self.assertNotEqual(refs[0], "core/usages.md#relationships")

    def test_at_most_two_sections_per_concept(self) -> None:
        result = tools().search("usage deletion", limit=10)

        self.assertLessEqual(result.count("core/usages.md#"), 2)

    def test_limit_is_respected(self) -> None:
        result = tools().search("crossplane", limit=1)

        self.assertIn("1. ", result)
        self.assertNotIn("\n2. ", result)

    def test_no_match_says_so(self) -> None:
        self.assertIn("No section matches", tools().search("kubelet"))

    def test_query_without_words_is_rejected(self) -> None:
        with self.assertRaises(CatalogToolError):
            tools().search("the of")


class ReadTest(unittest.TestCase):
    def test_section_read_omits_citations_by_default(self) -> None:
        result = tools().read("core/usages.md#behavior")

        self.assertIn("# Usage and ClusterUsage (core/usages.md)", result)
        self.assertIn("type: api | feature state: Beta", result)
        self.assertIn("## Behavior [#behavior]", result)
        self.assertNotIn("[^", result)
        self.assertNotIn("## Overview", result)
        self.assertIn("overview (~", result)

    def test_include_sources_returns_only_the_cited_footnotes(self) -> None:
        result = tools().read("core/usages.md#overview", include_sources=True)

        self.assertIn("[^usage-api]: [Usage API]", result)
        self.assertNotIn("[^usage-test]:", result)

    def test_small_concept_is_returned_whole(self) -> None:
        result = tools().read("core/usages.md")

        for slug in ("overview", "behavior", "replay", "relationships"):
            self.assertIn(f"[#{slug}]", result)
        self.assertNotIn("Other sections", result)

    def test_large_concept_stays_in_budget_and_lists_the_rest(self) -> None:
        result = tools().read("core/composition.md", max_tokens=300)

        self.assertIn("[#overview]", result)
        self.assertNotIn("[#pipeline]", result)
        self.assertIn('read with "core/composition.md#<name>": pipeline', result)
        self.assertLessEqual(estimate_tokens(result), 300)

    def test_oversized_section_is_truncated_with_a_notice(self) -> None:
        result = tools().read("core/composition.md#pipeline", max_tokens=300)

        self.assertIn("[Truncated: about", result)
        self.assertLessEqual(estimate_tokens(result), 300)

    def test_resolves_stem_and_title(self) -> None:
        self.assertIn("(core/usages.md)", tools().read("usages"))
        self.assertIn("(core/composition.md)", tools().read("Composition"))

    def test_unknown_concept_points_to_search(self) -> None:
        with self.assertRaisesRegex(CatalogToolError, "crossplane_search"):
            tools().read("core/missing.md")

    def test_unknown_section_lists_available_sections(self) -> None:
        with self.assertRaisesRegex(CatalogToolError, "overview, behavior"):
            tools().read("core/usages.md#missing")

    def test_rows_are_loaded_once(self) -> None:
        calls: list[int] = []

        def load() -> list[dict[str, Any]]:
            calls.append(1)
            return [dict(row) for row in ROWS]

        catalog = CatalogTools(load)
        catalog.search("usage")
        catalog.read("core/usages.md")

        self.assertEqual(len(calls), 1)

    def test_rows_are_indexed_again_when_the_version_changes(self) -> None:
        rows = [dict(row) for row in ROWS]
        version = [1]
        catalog = CatalogTools(lambda: [dict(row) for row in rows], lambda: version[0])

        self.assertIn("No section matches", catalog.search("kubelet"))
        rows.append(
            {
                "path": "core/kubelet.md",
                "type": "note",
                "title": "Kubelet",
                "description": "",
                "tags": [],
                "frontmatter": "{}",
                "body": "# Overview\n\nThe kubelet runs pods.\n",
            }
        )
        self.assertIn("No section matches", catalog.search("kubelet"))
        version[0] = 2

        self.assertIn("1. core/kubelet.md#overview", catalog.search("kubelet"))
        self.assertEqual(catalog.search("usage deletion").count("core/usages.md#"), 2)


if __name__ == "__main__":
    unittest.main()
