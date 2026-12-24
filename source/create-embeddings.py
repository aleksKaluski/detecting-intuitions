"""
Create vector representations of the texts in the corpus using intfloat/e5-small-v2.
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
import argparse
from sentence_transformers import SentenceTransformer
from datetime import datetime

def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for drawing the confusion matrix")
    parser.add_argument("corpus_path",
                         help="Path to the corpus file")
    
    args = parser.parse_args(argv)   

    # load tokenizer and model first 
    model = SentenceTransformer('intfloat/e5-small-v2')

    with open(args.corpus_path, "r", encoding="utf-8") as f:
        data = json.load(f)

        for entity in data:
            text = entity.get("text")
            embeddings = model.encode(text,
                                        normalize_embeddings=True,
                                        convert_to_numpy = True,
                                        show_progress_bar=False)
            
            entity.update({"embeddings": embeddings.tolist()})

        # fix the formatting
        data = json.dumps(data, indent=4, ensure_ascii=False)
        data_formatted = re.sub(r'"embeddings": \[[^\]]*\]', lambda m: " ".join(m.group().split()), data)

        
    # re-create filename
    timestamp = datetime.now()
    file_id = re.search(r"(?:^|/)([^/]{4})[^/]*$", args.corpus_path)
    file_id = str(file_id.group(1) if file_id else None)
    filename = str(file_id + '-' + str(timestamp.strftime("%Y-%m-%d")) + "-" + "emb")
    output_filepath=  Path("data") / f"{filename}.json"

    
    with open(output_filepath, "w", encoding="utf-8") as f:
        f.write(data_formatted)


if __name__ == "__main__":
    main()

           