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

from crossref.restful import Works
import json
from requests.exceptions import InvalidURL
import uuid
from isbnlib import meta, canonical
from isbnlib._exceptions import NotValidISBNError, NotRecognizedServiceError
from isbnlib.dev._exceptions import DataNotFoundAtServiceError, ISBNLibHTTPError, ISBNLibURLError, ServiceIsDownError, RecordMappingError
from helpers import check_file_existence

# service for ISBN files
SERVICE = "openl"
works = Works()


def standardize_doi(doi: str):
    pass

def standardize_isbn(isbn: str):
    standardized_isbn = canonical(isbnlike=isbn)
    if not standardized_isbn:
        print(f"[!] Invalid ISBN: {isbn}")
        return None
    return standardized_isbn


def standardize_doi_and_isbn(file_path: str | Path):
    """
    Goes thorugh the JSON file data and standardizes ISBNs and DOIs
    """
    check_file_existence(file_path=file_path)

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

        for record in data:
            record["doi"] = standardize_doi(record["doi"])
            record["isbn"] = standardize_isbn(record["doi"])




def query_single_doi(doi: str):
    """
    Retrives metadata based on DOI number from CrossRef.
    """
    try:
        metadata = works.doi(doi)
        if metadata == None:
            print(f"[?] No metadata for '{doi}'.")
        else:
            return metadata
    except InvalidURL:
        print(f"[!] DOI number is malformed")
        return None


def query_single_isbn(isbn: str):
    """
    Fetches metadata for a given ISBN number.
    """
    try:
        # standardize
        isbn = canonical(isbnlike=isbn)

        # fetch metadata
        metadata = meta(isbn, service=SERVICE)
        return metadata
    
    except DataNotFoundAtServiceError:
        print(f"[!] ISBN {isbn} not found in in the provider's library '{SERVICE}'")
        return None
    except RecordMappingError:
        print(f"[!] Failed to parse metadata for {isbn}")
        return None
    except Exception as e:
        print(f"[!] Unexpected error for {isbn}: {e}")
        return None
    

def load_paper_ids(file_path: str):

    check_file_existence(file_path=file_path)

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        for record in data:

            # generate unique ID
            id = str(uuid.uuid4())
            doi = record["doi"]
            isbn = record["isbn"]

            if doi != "":
                metadata = query_single_doi(doi=doi)
            else:
                metadata = query_single_isbn(isbn=isbn)


            print(metadata)

            # metadata = query_single_paper(id=doi)
            record.update({"id":id})
        # print(data)


load_paper_ids(file_path=r'data\raw_data.json')