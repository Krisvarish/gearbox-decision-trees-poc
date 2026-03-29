"""
Decision Tree Generator
GSoC 2026 - GEARBOx Decision Tree Generation

Builds priority-ordered decision trees from extracted clinical entities.
"""

import json
import os
from typing import Dict, List


class DecisionTreeGenerator:
    """Build a priority-ordered decision tree from extracted clinical entities."""

    # Criteria are evaluated in this order inside the tree (lower = earlier)
    PRIORITY_ORDER = {
        "AGE":                1,
        "AGE_RANGE":          1,
        "DIAGNOSIS":          2,
        "BONE_MARROW_BLASTS": 3,
        "DISEASE_STATUS":     4,
        "PERFORMANCE_STATUS": 5,
        "ORGAN_FUNCTION":     6,
        "EXCLUSIONS":         7,
    }

    # Maps entity types to the key name used in patient data dicts
    CRITERION_KEY_MAP = {
        "AGE":                "age",
        "AGE_RANGE":          "age",
        "DIAGNOSIS":          "diagnosis",
        "BONE_MARROW_BLASTS": "bone_marrow_blasts",
        "DISEASE_STATUS":     "disease_status",
        "PERFORMANCE_STATUS": "performance_status",
        "ORGAN_FUNCTION":     "organ_function",
    }

    def generate_tree(self, entities: List[Dict], trial_id: str, trial_name: str) -> Dict:
        """
        Build and return the complete decision tree dict.

        Args:
            entities: Extracted entities from one annotation.
            trial_id: NCT identifier or similar (e.g. 'NCT00042354').
            trial_name: Human-readable trial name.

        Raises:
            ValueError: If trial_id or trial_name are empty.
        """
        if not trial_id or not trial_name:
            raise ValueError("trial_id and trial_name must not be empty.")

        sorted_entities = sorted(
            entities,
            key=lambda e: self.PRIORITY_ORDER.get(e["type"], 99),
        )

        return {
            "metadata": {
                "tree_id":      f"{trial_id}_v1",
                "trial_id":     trial_id,
                "trial_name":   trial_name,
                "version":      "1.0",
                "entity_count": len(entities),
            },
            "root": self._build_node(sorted_entities, priority=1),
        }

    def _build_node(self, entities: List[Dict], priority: int) -> Dict:
        """Recursively construct decision nodes, one per entity."""

        if not entities:
            return {
                "type":    "LEAF",
                "result":  "ELIGIBLE",
                "message": "Patient meets all eligibility criteria",
            }

        current   = entities[0]
        remaining = entities[1:]

        criterion = self.CRITERION_KEY_MAP.get(current["type"], current["type"].lower())

        return {
            "type":        "DECISION",
            "criterion":   criterion,
            "operator":    current.get("operator", "=="),
            "value":       current.get("value", current.get("raw_text")),
            "min":         current.get("min"),
            "max":         current.get("max"),
            "unit":        current.get("unit"),
            "priority":    priority,
            "description": self._generate_description(current),
            "on_pass":     self._build_node(remaining, priority + 1),
            "on_fail": {
                "type":    "LEAF",
                "result":  "NOT_ELIGIBLE",
                "message": f"Patient does not meet criterion: {current['type']}",
            },
        }

    def _generate_description(self, entity: Dict) -> str:
        """Return a human-readable string for a single criterion node."""
        t = entity["type"]
        if t == "AGE":
            return f"Patient age {entity.get('operator', '==')} {entity['value']} years"
        if t == "AGE_RANGE":
            return f"Patient age between {entity['min']} and {entity['max']} years"
        if t == "DIAGNOSIS":
            return f"Primary diagnosis is {entity['value']}"
        if t == "BONE_MARROW_BLASTS":
            return f"Bone marrow blasts >= {entity['value']}%"
        if t == "PERFORMANCE_STATUS":
            return f"Performance status {entity.get('operator', '>=')} {entity['value']}"
        if t == "DISEASE_STATUS":
            return f"Disease status is {entity.get('value', entity.get('raw_text', ''))}"
        return entity.get("raw_text", str(entity))

    def save_tree(self, tree: Dict, filepath: str) -> None:
        """Serialize the decision tree to a JSON file."""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(tree, f, indent=2, ensure_ascii=False)

    def load_tree(self, filepath: str) -> Dict:
        """
        Load a previously saved decision tree from a JSON file.

        Raises:
            FileNotFoundError: If the file does not exist.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Tree file not found: {filepath}")
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)