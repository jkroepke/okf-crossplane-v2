from __future__ import annotations

import sys
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from definition_budget import fit_definition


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


if __name__ == "__main__":
    unittest.main()
