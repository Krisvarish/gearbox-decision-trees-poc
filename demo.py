"""
GEARBOx Decision Tree Generator - Demonstration
GSoC 2026 Proposal by Krisvarish Venkatesan

Complete end-to-end demonstration of the decision tree generation system.
"""

import json
from typing import Any, List, Tuple
import os

from doccano_parser import DoccanoParser
from tree_generator import DecisionTreeGenerator
from patient_matcher import PatientMatcher


def run_demo() -> None:
    print()
    print("GEARBOx Decision Tree Generator - Proof of Concept")
    print()

    # 1. Parse Doccano Annotations
    annotations = [
        {
            "text": "Patients must be <=21 years old with AML diagnosis and >=25% blasts",
            "labels": [
                [17, 27, "AGE"],      # "<=21 years"
                [37, 40, "DISEASE"],  # "AML"
                [54, 59, "PERCENT"],  # ">=25%"
            ],
        },
        {
            "text": "Eligible patients are 18-65 years with AML and KPS >= 60",
            "labels": [
                [22, 33, "AGE"],         # "18-65 years"
                [39, 42, "DISEASE"],     # "AML"
                [47, 56, "PERFORMANCE"], # "KPS >= 60"
            ],
        },
    ]

    parser = DoccanoParser()

    print("\n1. PARSING DOCCANO ANNOTATIONS")
    print("-" * 70)

    all_entities = []
    for i, annotation in enumerate(annotations, 1):
        entities = parser.parse_annotation(annotation)
        all_entities.append(entities)
        print(f"\nAnnotation {i}: {annotation['text']}")
        print(f"  → Extracted {len(entities)} entities:")
        for entity in entities:
            print(f"      {entity}")

    # 2. Generate Decision Trees
    print("\n\n2. GENERATING DECISION TREES")
    print("-" * 70)

    generator = DecisionTreeGenerator()

    tree_a = generator.generate_tree(
        all_entities[0],
        trial_id="NCT00042354",
        trial_name="Phase II Study of Clofarabine in Pediatric AML",
    )
    tree_b = generator.generate_tree(
        all_entities[1],
        trial_id="NCT00099372",
        trial_name="Adult AML with Age Range and Performance Status",
    )

    print("\nTree A (NCT00042354):")
    print(json.dumps(tree_a, indent=2, ensure_ascii=False))

    print("\n\nTree B (NCT00099372) - exercises AGE_RANGE logic:")
    print(json.dumps(tree_b, indent=2, ensure_ascii=False))

    # Test save/load functionality
    tree_path = os.path.join(os.path.dirname(__file__), "tree_NCT00042354.json")
    generator.save_tree(tree_a, tree_path)
    reloaded_tree = generator.load_tree(tree_path)
    assert reloaded_tree["metadata"]["trial_id"] == "NCT00042354"
    print(f"\n✓ Tree A saved to {tree_path} and reloaded successfully")

    # 3. Patient Matching (Batch)
    print("\n\n3. PATIENT MATCHING")
    print("-" * 70)

    patients_a = [
        {"patient_id": "P001", "age": 15, "diagnosis": "AML", "bone_marrow_blasts": 30},
        {"patient_id": "P002", "age": 25, "diagnosis": "AML", "bone_marrow_blasts": 35},
        {"patient_id": "P003", "age": 18, "diagnosis": "CML", "bone_marrow_blasts": 40},
        {"patient_id": "P004", "age": 10, "diagnosis": "aml", "bone_marrow_blasts": 28},
        {"patient_id": "P005", "age": 8, "diagnosis": "AML", "bone_marrow_blasts": 20},
    ]

    matcher = PatientMatcher()
    results_a = matcher.evaluate_batch(patients_a, tree_a)

    print("\nBatch Results for Tree A (NCT00042354):")
    for res in results_a:
        print(f"\n  {res['patient_id']} → {res['result']}")
        print(f"    Path: {' → '.join(res['evaluation_path'])}")

    patients_b = [
        {"patient_id": "P006", "age": 45, "diagnosis": "AML", "performance_status": 70},
        {"patient_id": "P007", "age": 70, "diagnosis": "AML", "performance_status": 80},
        {"patient_id": "P008", "age": 50, "diagnosis": "AML", "performance_status": 40},
    ]

    results_b = matcher.evaluate_batch(patients_b, tree_b)

    print("\n\nBatch Results for Tree B (NCT00099372):")
    for res in results_b:
        print(f"\n  {res['patient_id']} → {res['result']}")
        print(f"    Path: {' → '.join(res['evaluation_path'])}")

    # 4. Input Validation

    print("\n\n4. INPUT VALIDATION")
    print("-" * 70)

    bad_cases: List[Tuple[str, Any]] = [
        ("Missing 'labels' key", {"text": "some text"}),
        ("Out-of-range span", {"text": "short", "labels": [[0, 999, "AGE"]]}),
        ("Malformed span", {"text": "short", "labels": [[0, 2]]}),
    ]

    for description, bad_annotation in bad_cases:
        try:
            parser.parse_annotation(bad_annotation)
            print(f"  ✗ {description}: no error raised (unexpected)")
        except (ValueError, KeyError) as e:
            print(f"  ✓ {description}: {type(e).__name__} raised correctly")

    try:
        generator.generate_tree([], "", "Some Trial")
    except ValueError:
        print("  ✓ Empty trial_id: ValueError raised correctly")
    
    print()
    print("POC COMPLETE - All components working as expected")
    print()


if __name__ == "__main__":
    run_demo()