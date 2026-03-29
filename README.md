# GEARBOx Decision Tree Generator - Proof of Concept

GSoC 2026 Proposal by Krisvarish Venkatesan

This proof-of-concept demonstrates automated decision tree generation from clinical trial eligibility criteria annotations for the GEARBOx pediatric cancer trial matching system.

## What This Does

1. Parses Doccano annotation files (JSONL format)
2. Extracts structured clinical entities (age, diagnosis, biomarkers)
3. Generates priority-ordered decision trees in JSON format
4. Evaluates patient data against trees for eligibility determination

## Components

- **`doccano_parser.py`** - Parses Doccano JSONL exports and extracts entities
- **`tree_generator.py`** - Builds decision trees with priority ordering
- **`patient_matcher.py`** - Evaluates patients against decision trees
- **`demo.py`** - Complete end-to-end demonstration

## Quick Start
```bash
# Run the demonstration
python demo.py
```

## Example Output
```
Annotation 1: Patients must be <=21 years old with AML diagnosis and >=25% blasts
  → Extracted 3 entities:
      {'type': 'AGE', 'operator': '<=', 'value': 21, 'unit': 'years'}
      {'type': 'DIAGNOSIS', 'value': 'AML'}
      {'type': 'BONE_MARROW_BLASTS', 'operator': '>=', 'value': 25, 'unit': 'percent'}

Patient P001 → ELIGIBLE
  Path: age <= 21: PASS → diagnosis = AML: PASS → blasts >= 25%: PASS
```

## Features Demonstrated

- JSONL parsing with error handling
- Entity extraction (AGE, DIAGNOSIS, BIOMARKER, PERFORMANCE_STATUS)
- AGE_RANGE support (e.g., 18-65 years)
- Priority-based tree construction
- Batch patient evaluation
- Case-insensitive diagnosis matching
- Comprehensive input validation

## Technical Details

### Priority Ordering

Criteria are evaluated in this order for optimal fail-fast performance:

1. AGE (most restrictive)
2. DIAGNOSIS (fundamental requirement)
3. BONE_MARROW_BLASTS (disease marker)
4. BIOMARKER (molecular characteristics)
5. PERFORMANCE_STATUS (functional capacity)
6. ORGAN_FUNCTION (safety requirements)
7. EXCLUSIONS (final disqualifiers)

### Decision Tree JSON Format
```json
{
  "metadata": {
    "tree_id": "NCT00042354_v1",
    "trial_id": "NCT00042354",
    "trial_name": "Phase II Study of Clofarabine in Pediatric AML",
    "version": "1.0"
  },
  "root": {
    "type": "DECISION",
    "criterion": "age",
    "operator": "<=",
    "value": 21,
    "priority": 1,
    "on_pass": { ... },
    "on_fail": { ... }
  }
}
```

## Related Links

- **Full GSoC Proposal**: [link to PDF when uploaded]
- **GEARBOx Project**: https://github.com/chicagopcdc
- **Organization**: Data for the Common Good (University of Chicago)

## Author

**Krisvarish Venkatesan**  
- GitHub: [@Krisvarish](https://github.com/Krisvarish)
- Email: kris7varish@gmail.com
- GSoC 2026 Applicant

## License

MIT License - This is demonstration code for a GSoC proposal.