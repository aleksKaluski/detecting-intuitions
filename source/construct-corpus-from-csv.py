"""
Simple script from construction the corpus from Excel file.
"""

import sys
from pathlib import Path
import os

# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 

import json
import uuid
import argparse
import csv


def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for construct-corpus-from-csv.py")
    parser.add_argument("csv_path",
                         help="Path to CSV file with the corpus examples.")
    
    parser.add_argument("del",
                        default=",",
                         help="Deliminer for the CSV file. Deafult: ','")
    

    args = parser.parse_args(argv)    


    csv_path = args.csv_path

    raw_jason_content = []

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            raw_jason_content.append({"doi": row.get("doi",""),
                                      "isbn": row.get("isbn",""),
                                      "category": row.get("category",""),
                                      "text": row.get("text","")})
            
    # create file path
    file_id = str(uuid.uuid4())[:4]
    file_path=Path("data") / f"raw_data_{file_id}.json"

    # write to JSON
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(raw_jason_content, f, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    main()