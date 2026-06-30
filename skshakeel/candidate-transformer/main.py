import os
import json
import argparse
import logging
from extract import parse_csv, parse_ats, parse_github, parse_resume
from merge import merge_records
from output import project_record, load_schema, validate_record

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def main():
    parser = argparse.ArgumentParser(description="Multi-Source Candidate Data Transformer")
    parser.add_argument("--input-dir", default="input", help="Directory containing input files")
    parser.add_argument("--output-file", default="output.json", help="Path to output JSON file")
    parser.add_argument("--config", default="config/output_config.json", help="Path to output configuration")
    parser.add_argument("--schema", default="output/schema.json", help="Path to JSON schema")
    
    args = parser.parse_args()
    
    all_records = []
    
    # 1. Extraction Layer
    if not os.path.exists(args.input_dir):
        logging.error(f"Input directory {args.input_dir} not found.")
        return
        
    for filename in os.listdir(args.input_dir):
        filepath = os.path.join(args.input_dir, filename)
        try:
            if filename.endswith(".csv"):
                logging.info(f"Parsing CSV: {filename}")
                all_records.extend(parse_csv(filepath))
            elif filename.endswith("ats.json"):
                logging.info(f"Parsing ATS JSON: {filename}")
                all_records.extend(parse_ats(filepath))
            elif filename.endswith("github.json"):
                logging.info(f"Parsing GitHub JSON: {filename}")
                all_records.extend(parse_github(filepath))
            elif filename.endswith(".pdf") or filename.endswith("resume.txt"):
                logging.info(f"Parsing Resume: {filename}")
                all_records.extend(parse_resume(filepath))
            else:
                logging.warning(f"Unsupported file format: {filename}")
        except Exception as e:
            logging.error(f"Error parsing {filename}: {e}")
            
    logging.info(f"Extracted {len(all_records)} raw records.")
    
    # 2. Merge Layer
    merged_records = merge_records(all_records)
    logging.info(f"Merged into {len(merged_records)} canonical profiles.")
    
    # 3. Output Layer (Projection and Validation)
    try:
        with open(args.config, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except Exception as e:
        logging.error(f"Error loading config: {e}")
        config = {}
        
    try:
        schema = load_schema(args.schema)
    except Exception as e:
        logging.error(f"Error loading schema: {e}")
        schema = {}
        
    final_output = []
    
    for rec in merged_records:
        # Validate canonical record
        if schema and not validate_record(rec, schema):
            logging.warning(f"Canonical record failed validation for candidate: {rec.get('full_name')}")
            # Continuing anyway for projection
            
        # Project record
        projected = project_record(rec, config)
        final_output.append(projected)
        
    # Write Output
    with open(args.output_file, 'w', encoding='utf-8') as f:
        json.dump(final_output, f, indent=2)
        
    logging.info(f"Successfully wrote {len(final_output)} records to {args.output_file}")

if __name__ == "__main__":
    main()
