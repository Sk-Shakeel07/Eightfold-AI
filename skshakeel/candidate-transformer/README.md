# Multi-Source Candidate Data Transformer

A deterministic and explainable data transformation pipeline that consolidates candidate information from multiple heterogeneous sources into a single canonical candidate profile.

## Features

- **Heterogeneous Sources:** Parses CSV, JSON, PDF (resumes).
- **Normalization:** Standardizes dates, phone numbers, emails, and skills.
- **Merge & Conflict Resolution:** Deduplicates based on high-confidence identifiers (email, phone, etc.).
- **Provenance & Confidence:** Tracks origin of each field and calculates overall confidence scores.
- **Configurable Output:** Runtime configurable output based on a JSON schema projection.

## Getting Started

1. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```
2. Place input files (CSV, JSON, PDF) in the `input/` directory.
3. Run the pipeline:
   ```bash
   python main.py
4. Specify a configuration file and output location:

   ```bash
   python main.py --config config/default_config.json --output-file default_output.json

5. Generate a custom output:

   ```bash
   python main.py --config config/custom_config.json --output-file custom_output.json

---

