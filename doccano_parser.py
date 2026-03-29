"""
Doccano Annotation Parser
GSoC 2026 - GEARBOx Decision Tree Generation

Parses Doccano JSONL exports and extracts structured clinical entities.
"""

import json
import os
import re
from typing import Dict, List, Optional


class DoccanoParser:
    """
    Parse Doccano JSONL output and extract structured clinical entities.

    Doccano exports one JSON object per line. Each object has a 'text'
    field (the raw criterion sentence) and a 'labels' field (a list of
    [start, end, label_type] spans). Character offsets are Unicode code
    point indices, not byte offsets — Python string slicing works directly.
    """

    def parse_jsonl_file(self, filepath: str) -> List[List[Dict]]:
        """
        Read a Doccano .jsonl export and return entities for every annotation.

        Args:
            filepath: Path to the .jsonl file.

        Returns:
            A list where each element is the entity list for one annotation line.

        Raises:
            FileNotFoundError: If the file does not exist.
            ValueError: If a line is not valid JSON or is missing required keys.
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Annotation file not found: {filepath}")

        results = []
        with open(filepath, "r", encoding="utf-8") as f:
            for line_number, line in enumerate(f, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    annotation = json.loads(line)
                except json.JSONDecodeError as e:
                    raise ValueError(f"Invalid JSON on line {line_number}: {e}")
                results.append(self.parse_annotation(annotation))
        return results

    def parse_annotation(self, annotation: Dict) -> List[Dict]:
        """
        Parse a single Doccano annotation dict and return structured entities.

        Args:
            annotation: Dict containing 'text' (str) and 'labels' (list of spans).

        Returns:
            List of entity dicts. Unknown label types fall back to a raw dict
            so no annotated span is silently dropped.

        Raises:
            ValueError: If 'text' or 'labels' keys are missing, or a span is invalid.
        """
        if "text" not in annotation or "labels" not in annotation:
            raise ValueError("Annotation must contain 'text' and 'labels' keys.")

        text = annotation["text"]
        entities = []

        for span in annotation["labels"]:
            if len(span) != 3:
                raise ValueError(f"Each label must be [start, end, type], got: {span}")

            start, end, label_type = span

            if start < 0 or end > len(text) or start >= end:
                raise ValueError(
                    f"Span [{start}, {end}] is out of range for text of length {len(text)}."
                )

            entity_text = text[start:end]
            entity = self._extract_entity(entity_text, label_type)
            if entity:
                entities.append(entity)

        return entities

    def _extract_entity(self, text: str, label_type: str) -> Optional[Dict]:
        """Convert a raw span string into a typed entity dict."""

        if label_type == "AGE":
            # Matches "<=21 years", "18-65 years", ">= 18 years", etc.
            match = re.search(r"(<=|>=|≤|≥)?(\d+)(?:\s*-\s*(\d+))?\s*years?", text)
            if match:
                operator, min_age, max_age = match.groups()
                if max_age:
                    return {
                        "type": "AGE_RANGE",
                        "min": int(min_age),
                        "max": int(max_age),
                        "unit": "years",
                    }
                return {
                    "type": "AGE",
                    "operator": operator or "==",
                    "value": int(min_age),
                    "unit": "years",
                }

        elif label_type == "DISEASE":
            return {
                "type": "DIAGNOSIS",
                "value": text.strip().upper().replace(" ", "_"),
            }

        elif label_type == "PERCENT":
            match = re.search(r"(\d+)", text)
            if match:
                return {
                    "type": "BONE_MARROW_BLASTS",
                    "operator": ">=",
                    "value": int(match.group(1)),
                    "unit": "percent",
                }

        elif label_type == "PERFORMANCE":
            match = re.search(r"(\d+)", text)
            if match:
                return {
                    "type": "PERFORMANCE_STATUS",
                    "operator": ">=",
                    "value": int(match.group(1)),
                }

        # Unknown or unmatched label: preserve the raw text
        return {"type": label_type, "raw_text": text}