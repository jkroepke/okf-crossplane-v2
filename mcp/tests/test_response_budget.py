from __future__ import annotations

import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from response_budget import (
    DocumentSectionNotFound,
    document_sections,
    fit_definition,
    fit_document,
)


def crd(field_count: int, description: str) -> str:
    properties = {
        f"field{index}": {
            "type": "object",
            "description": description,
            "properties": {
                "description": {"type": "string", "description": description},
                "nested": {
                    "type": "object",
                    "properties": {"leaf": {"type": "string"}},
                },
            },
        }
        for index in range(field_count)
    }
    return yaml.safe_dump(
        {
            "kind": "CustomResourceDefinition",
            "spec": {
                "versions": [
                    {
                        "name": "v1beta1",
                        "schema": {"openAPIV3Schema": {"properties": properties}},
                    }
                ]
            },
        },
        sort_keys=False,
    )


class FitDefinitionTest(unittest.TestCase):
    def test_small_definition_is_unchanged(self) -> None:
        definition = crd(2, "short")

        self.assertEqual(fit_definition(definition, 10_000), (definition, None))

    def test_zero_budget_disables_the_limit(self) -> None:
        definition = crd(50, "long " * 50)

        self.assertEqual(fit_definition(definition, 0), (definition, None))

    def test_descriptions_are_dropped_first(self) -> None:
        definition = crd(5, "long " * 200)

        reduced, note = fit_definition(definition, 3_000)

        self.assertLessEqual(len(reduced), 3_000)
        assert note is not None
        self.assertIn("descriptions were omitted", note)
        self.assertNotIn("collapsed", note)
        schema = yaml.safe_load(reduced)["spec"]["versions"][0]["schema"]
        field = schema["openAPIV3Schema"]["properties"]["field0"]
        self.assertNotIn("description", field)
        self.assertEqual(field["properties"]["description"], {"type": "string"})
        self.assertEqual(
            field["properties"]["nested"]["properties"]["leaf"], {"type": "string"}
        )

    def test_deep_objects_are_collapsed_when_still_too_large(self) -> None:
        definition = crd(200, "long " * 10)

        reduced, note = fit_definition(definition, 4_000)

        self.assertLessEqual(len(reduced), 4_000)
        assert note is not None
        self.assertIn("collapsed", note)
        self.assertIn(".properties.forProvider", note)
        self.assertIn("<collapsed:", reduced)
        self.assertEqual(yaml.safe_load(reduced)["kind"], "CustomResourceDefinition")


DOCUMENT = (
    """---
page_title: aws_s3_bucket
---

# Resource: aws_s3_bucket

Provides a bucket.

## Example Usage

```terraform
## Not a heading
resource "aws_s3_bucket" "example" {}
```

## Argument Reference

* `bucket` - The name.

### Lifecycle Rule

"""
    + ("* `rule` - A rule.\n" * 40)
    + """
### Logging

* `target_bucket` - The target.

## Import

Import by name.
"""
)


class FitDocumentTest(unittest.TestCase):
    def test_sections_nest_level_three_under_level_two(self) -> None:
        self.assertEqual(
            [section.name for section in document_sections(DOCUMENT)],
            [
                "Example Usage",
                "Argument Reference",
                "Argument Reference > Lifecycle Rule",
                "Argument Reference > Logging",
                "Import",
            ],
        )

    def test_document_within_budget_is_unchanged(self) -> None:
        self.assertEqual(fit_document(DOCUMENT, 0), (DOCUMENT, {}))
        self.assertEqual(fit_document(DOCUMENT, 100_000), (DOCUMENT, {}))

    def test_long_document_keeps_leading_sections_and_lists_all(self) -> None:
        content, notes = fit_document(DOCUMENT, 400)

        self.assertLessEqual(len(content), 400)
        self.assertIn("## Example Usage", content)
        self.assertNotIn("## Argument Reference", content)
        self.assertIn("`section`", notes["content_reduced"])
        names = [section["name"] for section in notes["content_sections"]]
        self.assertIn("Import", names)
        self.assertIn("Argument Reference > Lifecycle Rule", names)

    def test_section_is_selected_case_insensitively(self) -> None:
        content, notes = fit_document(DOCUMENT, 0, "argument reference")

        self.assertTrue(content.startswith("## Argument Reference"))
        self.assertIn("### Logging", content)
        self.assertNotIn("## Import", content)
        self.assertEqual(notes, {"content_section": "Argument Reference"})

    def test_subsection_is_selected_by_its_own_name(self) -> None:
        content, notes = fit_document(DOCUMENT, 0, "Logging")

        self.assertTrue(content.startswith("### Logging"))
        self.assertNotIn("## Import", content)
        self.assertEqual(notes["content_section"], "Argument Reference > Logging")

    def test_oversized_section_is_cut_and_lists_its_subsections(self) -> None:
        content, notes = fit_document(DOCUMENT, 300, "Argument Reference")

        self.assertLessEqual(len(content), 300)
        self.assertIn("subsections", notes["content_reduced"])
        self.assertEqual(
            [section["name"] for section in notes["content_sections"]],
            ["Argument Reference > Lifecycle Rule", "Argument Reference > Logging"],
        )

    def test_unknown_section_lists_the_available_sections(self) -> None:
        with self.assertRaisesRegex(DocumentSectionNotFound, "Example Usage"):
            fit_document(DOCUMENT, 0, "Timeouts")


if __name__ == "__main__":
    unittest.main()
