"""
Patient Matcher
GSoC 2026 - GEARBOx Decision Tree Generation

Evaluates patient records against decision trees for eligibility determination.
"""

from typing import Any, Dict, List


class PatientMatcher:
    """Evaluate patient records against a decision tree."""

    def evaluate(self, patient_data: Dict, tree: Dict) -> Dict:
        """
        Walk the tree for a single patient and return the eligibility result.

        Args:
            patient_data: Dict of clinical fields. The 'diagnosis' value is
                          normalised to uppercase before comparison so that
                          'aml' and 'AML' both match.
            tree: Decision tree dict produced by DecisionTreeGenerator.

        Returns:
            Dict with keys: trial_id, patient_id, eligible (bool), result,
            message, evaluation_path (list of step strings).
        """
        # Normalise diagnosis to uppercase to avoid silent case-mismatch failures
        normalised = dict(patient_data)
        if "diagnosis" in normalised and isinstance(normalised["diagnosis"], str):
            normalised["diagnosis"] = normalised["diagnosis"].upper()

        path: List[str] = []
        result = self._traverse(tree["root"], normalised, path)

        return {
            "trial_id":        tree["metadata"]["trial_id"],
            "patient_id":      patient_data.get("patient_id", "unknown"),
            "eligible":        result["result"] == "ELIGIBLE",
            "result":          result["result"],
            "message":         result["message"],
            "evaluation_path": path,
        }

    def evaluate_batch(self, patients: List[Dict], tree: Dict) -> List[Dict]:
        """
        Evaluate a list of patients against the same tree.
        
        Args:
            patients: List of patient data dicts.
            tree: Decision tree dict.
        
        Returns:
            List of result dicts in the same order as the input.
        """
        return [self.evaluate(p, tree) for p in patients]

    def _traverse(self, node: Dict, patient_data: Dict, path: List[str]) -> Dict:
        """
        Iterative tree traversal. Avoids Python's recursion limit on
        trees with many chained criteria.
        """
        while node["type"] != "LEAF":
            criterion     = node["criterion"]
            operator      = node.get("operator", "==")
            expected      = node["value"]
            patient_value = patient_data.get(criterion)

            if node.get("min") is not None and node.get("max") is not None:
                # Range check for AGE_RANGE nodes
                v = patient_value if patient_value is not None else -1
                passes = node["min"] <= v <= node["max"]
                path.append(
                    f"{criterion} in [{node['min']}, {node['max']}]: "
                    f"{'PASS' if passes else 'FAIL'}"
                )
            else:
                passes = self._evaluate_condition(patient_value, operator, expected)
                path.append(
                    f"{criterion} {operator} {expected}: "
                    f"{'PASS' if passes else 'FAIL'}"
                )

            node = node["on_pass"] if passes else node["on_fail"]

        return node

    def _evaluate_condition(self, patient_value: Any, operator: str, expected: Any) -> bool:
        """Evaluate a single scalar condition. Returns False if value is missing."""
        if patient_value is None:
            return False

        ops = {
            "==": lambda a, b: a == b,
            "!=": lambda a, b: a != b,
            ">=": lambda a, b: a >= b,
            "<=": lambda a, b: a <= b,
            "≥":  lambda a, b: a >= b,  # Unicode variant
            "≤":  lambda a, b: a <= b,  # Unicode variant
            ">":  lambda a, b: a > b,
            "<":  lambda a, b: a < b,
        }
        fn = ops.get(operator)
        return fn(patient_value, expected) if fn else False