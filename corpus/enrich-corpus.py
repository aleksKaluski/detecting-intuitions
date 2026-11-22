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
import re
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
    Standarzizes ISBN numbers.
    """
    if isbn == "":
        return None
    
    standardized_isbn = canonical(isbnlike=isbn)
    if not standardized_isbn:
        print(f"[!] Invalid ISBN: {isbn}")
        return None
    return standardized_isbn


# def standardize_doi_and_isbn(file_path: str | Path):
#     """
#     Goes thorugh the JSON file data and standardizes ISBNs and DOIs
#     """

#     file_path = Path(file_path)
#     check_file_existence(file_path=file_path)

#     with open(file_path, 'r', encoding='utf-8') as f:
#         data = json.load(f)

#         for record in data:
#             record["doi"] = standardize_doi(record["doi"])
#             record["isbn"] = standardize_isbn(record["isbn"])

#         # take the name
#         new_name = file_path.name
#         print(new_name)


#         # with open("data.json", "w", encoding="utf-8") as f:
#         #     json.dump(data, f, indent=4, ensure_ascii=False)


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
        print(f"[!] DOI number is malformed '{doi}'")
        return None


def query_single_isbn(isbn: str):
    """
    Fetches metadata for a given ISBN number.
    """
    try:
        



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
    

def enrich_metadata(file_path: str):

    check_file_existence(file_path=file_path)

    isbn_counter = 0
    doi_counter = 0
    filename = str(uuid.uuid4())

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

        for record in data:
            # generate unique ID
            id = str(uuid.uuid4())

            # fetch and standardize doi and isbn
            doi = standardize_doi(record["doi"])
            isbn = standardize_isbn(record["isbn"])

            if doi != "" and doi != None:
                metadata = query_single_doi(doi=doi)
                doi_counter += 1
            elif isbn != "" and isbn != None:
                metadata = query_single_isbn(isbn=isbn)
                isbn_counter += 1
            else:
                print("[!] Failed to fetch metadata...")

    # new filename
    output_filepath= 'data/' + filename + '.json'
    with open(output_filepath, "w", encoding="utf-8") as f:
        # json.dump(data, f, indent=4, ensure_ascii=False)
        pass
        

    print(f"Fetched {isbn_counter + doi_counter} records. It contains {doi_counter} DOI records and {isbn_counter} ISBN records")

            


            
            # record.update({"id":id})
        # print(data)
            # record.update({"id":id})
# enrich_metadata(file_path='data/raw_data.json')
# print(os.getcwd())
# load_paper_ids(file_path=r'data/raw_data.json')

# standardize_doi_and_isbn(file_path="data/raw_data.json")


isbn = standardize_isbn("0-439-02348-3")
print(query_single_isbn(isbn=isbn))