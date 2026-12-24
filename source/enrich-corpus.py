"""
This module enriches the results manually saved into a JSON file with data fetch from CrossRef (DOI) or chosen ISBN
provider (ISBN). The code doesn't need an API key and saves results automatically.
"""

import sys
from pathlib import Path
import os


# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 

import json
import re
import requests
import uuid
from dotenv import load_dotenv
from datetime import datetime
from colorama import Fore, Style
import argparse
from sentence_transformers import SentenceTransformer


# load env
load_dotenv()
CROSSREF_URL = os.getenv('WORKS_URL')
EMAIL = os.getenv('EMAIL')

# types of books for crossref
BOOK_TYPES = ("book", "monograph", "edited-book", "reference-book")

def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for drawing the confusion matrix")
    parser.add_argument("corpus_path",
                         help="Path to the corpus file")
    
    args = parser.parse_args(argv)   

    def standardize_doi(doi: str):
        """
        Standardizes DOI numbers.
        """
        if doi == "":
            return None

        match = re.search(r"10\.\d{4,9}/\S+", doi.strip())
        if match:
            return match.group(0)
        
        print(f"[!] Invalid DOI: {doi}")
        return None


    def standardize_isbn(isbn: str):
        """
        Standardizes ISBN numbers using regular expressions. Accepts ISBN-10 and ISBN-13
        in various formats.
        """
        if isbn == "":
            return None

        # strip whitespace and remove an optional "ISBN" prefix )
        cleaned = isbn.strip()
        cleaned = re.sub(r'^ISBN[:\-\s]*', '', cleaned, flags=re.IGNORECASE)

        # remove all remaining hyphens and whitespace
        cleaned = re.sub(r'[-\s]', '', cleaned)

        # ISBN-10
        if re.fullmatch(r'\d{9}[\dXx]', cleaned):
            return cleaned.upper()

        # ISBN-13
        if re.fullmatch(r'(?:978|979)\d{10}', cleaned):
            return cleaned

        print(f"[!] Invalid ISBN: {isbn}")
        return None


    def query_single_doi(doi: str) -> dict:
        """
        Retrives metadata based on DOI number from CrossRef.
        """

        # try getting the response
        try:
            response = requests.get(f"{CROSSREF_URL}{doi}?mailto={EMAIL}", timeout=(5, 30))
        
        except requests.RequestException as e: 
            print(f"[!] Request failed for {doi}: {e}")
            return {}

        # check the response status
        if response.status_code == 404:
            print(f"[!] Not in Crossref:{doi}")
            return {}
        if not response.ok:
            print(f"[!] HTTP {response.status_code} for {doi}")
            return {}

        # return the value
        try:
            return response.json()["message"]
        except (ValueError, KeyError) as e:
            print(f"Bad response body for {doi}: {e}")
            return {}


    def query_single_isbn(isbn: str) -> dict:
        """
        Retrives metadata based on ISBN number from CrossRef.
        """

        # try getting the response
        try:
            response = requests.get(
                "https://api.crossref.org/works",
                params={"filter": f"isbn:{isbn}", "rows": 100, "mailto": EMAIL},
                timeout=(5, 30),
            )

        except requests.RequestException as e: 
            print(f"[!] Request failed for {isbn}: {e}")
            return {}

        # check the response status
        if not response.ok:
            print(f"[!] HTTP {response.status_code} for {isbn}")
            return {}

        # return value
        try:
            message = response.json()["message"]
            items = message["items"]
        except (ValueError, KeyError) as e:
            print(f"[!] Bad response body for {isbn}: {e}")
            return {}

        if not items:
            print(f"[!] Not in Crossref: {isbn}")
            return {}
        return message



    def organize_doi_metadata(metadata: dict, entity_id: str) -> dict:
        """
        Organize messy metadata retrived by CrossRef with DOI.
        """
            
        title = metadata.get("title", None)
        author = metadata.get("author", None)
        doi = metadata.get("DOI", None)
        references = metadata.get("is-referenced-by-count", None)
        issuded_date = metadata.get("issued", {}).get("date-parts", [[None]])[0][0]
        publication_type = metadata.get("type", None)
        publisher = metadata.get("publisher", None)

        organized = {
            "entity_id": entity_id,
            "title" : title,
            "author": author,
            "doi": doi,
            "references": references,
            "issuded_date": issuded_date,
            "publication_type": publication_type,
            "publisher": publisher
            }
        return organized


    def organize_isbn_metadata(metadata: dict, entity_id: str) -> dict:
        """
        Organize messy metadata retrived by CrossRef with ISBN.
        """

        # take the book, not the chapters!
        if metadata != {}:
            filtered_metadata = next((item for item in metadata["items"] if item.get("type") in BOOK_TYPES), {})
            if filtered_metadata == {}:
                print("[!] No book-level record in Crossref results (only chapters or other types)")
        else:
            filtered_metadata = metadata

        title = filtered_metadata.get("title", None)
        author = filtered_metadata.get("author", None)
        doi = filtered_metadata.get("DOI", None)
        references = filtered_metadata.get("is-referenced-by-count", None)
        issuded_date = filtered_metadata.get("issued", {}).get("date-parts", [[None]])[0][0]
        publication_type = filtered_metadata.get("type", None)
        publisher = filtered_metadata.get("publisher", None)

        organized = {
            "entity_id": entity_id,
            "title" : title,
            "author": author,
            "doi": doi,
            "references": references,
            "issuded_date": issuded_date,
            "publication_type": publication_type,
            "publisher": publisher
            }
        return organized


    def enrich_metadata(file_path: str):
        """
        Function that performs the whole procedure of enriching the file 
        raw data file.
        """

        isbn_counter = 0
        doi_counter = 0


        # json with the result
        enriched_json = []
        print(f"{Fore.BLUE}")
        print('*'*50)
        print(f"Enriching metada for '{file_path}'...")
        print('*'*50)
        print(f"{Style.RESET_ALL}")

        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

            for record in data:
                # generate unique ID
                entity_id = str(uuid.uuid4())
                print(f"\nPaper {entity_id}")

                # fetch and standardize doi and isbn
                doi = standardize_doi(record["doi"])
                isbn = standardize_isbn(record["isbn"])

                if doi != "" and doi != None:
                    # retrive metadata
                    metadata = query_single_doi(doi=doi)

                    # organize it!
                    organized_metadata = organize_doi_metadata(metadata=metadata, entity_id=entity_id)
                    organized_metadata.update({"text": record["text"], "category": record["category"]})

                    # add to the output file
                    if organized_metadata["doi"] is not None:
                        enriched_json.append(organized_metadata)
                        doi_counter += 1
                    else:
                        print("[!] Failed to fetch metadata...")

                elif isbn != "" and isbn != None:
                    metadata = query_single_isbn(isbn=isbn)

                    organized_metadata = organize_isbn_metadata(metadata=metadata, entity_id=entity_id)
                    organized_metadata.update({"text": record["text"], "category": record["category"]})

                    if organized_metadata["doi"] is not None:
                        enriched_json.append(organized_metadata)
                        isbn_counter += 1
                    else:
                        print("[!] Failed to fetch metadata...")

        # new filename
        timestamp = datetime.now()
        filename = str(uuid.uuid4())[:4] + '-' + str(timestamp.strftime("%Y-%m-%d"))
        output_filepath=  Path("data") / f"{filename}.json"

        with open(output_filepath, "w", encoding="utf-8") as f:
            json.dump(enriched_json, f, indent=4, ensure_ascii=False)

        print(f"Fetched {isbn_counter + doi_counter} records. It contains {doi_counter} DOI records and {isbn_counter} ISBN records")


    enrich_metadata(file_path=args.corpus_path)

if __name__ == "__main__":
    main()