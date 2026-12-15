import sys
from pathlib import Path
import os

# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 

from gliner2 import AutoExtractor
import json
import uuid
import argparse

from datetime import datetime



def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for gliner2.5-decide.py script.")
    parser.add_argument("corpus_path",
                         help="Path to corpus.")
    
    parser.add_argument("prompts_path",
                         help="Path to JSON with prompts")
    
    parser.add_argument("--chosen_prompts",
                        nargs="+",
                        default=["all"],
                        help="Give list of chosen prompts to test e.g. --chosen_prompts sui-generis dispositions")


    args = parser.parse_args(argv)    


    model = AutoExtractor.from_pretrained("fastino/GLiNER2.5-Decide")

    with open(args.prompts_path, encoding="utf-8") as f:
        prompts = json.load(f)

        if "all" not in args.chosen_prompts:
            prompts = [prompt for prompt in prompts if prompt["label_name"] in args.chosen_prompts]

        if not prompts:
            parser.error(f"No prompts in {args.prompts_path} match {args.chosen_prompts}")
    # print(prompts)
    # print(json.dumps(prompts, indent=2, ensure_ascii=False))

    for prompt in prompts:

        label_name = prompt["label_name"]
        labels = prompt["labels"]

        timestamp = datetime.now()
        general_result = {"model": "fastino/GLiNER2.5-Decide",
                        "fine_tuned": False,
                        "label_name": label_name,
                        "labels": labels,
                        "date": timestamp.strftime("%Y-%m-%d"),
                        "time": timestamp.strftime("%H:%M:%S"),
                        "classification_results": [] 
                        }


        # print(general_result)
        with open(args.corpus_path, encoding="utf-8") as f:
            corpus = json.load(f)

            for entity in corpus:
                text = entity["text"]
                # print(json.dumps(entity, indent=2, ensure_ascii=False))
                classification_result = model.classify_text(text,
                                            {"intuition": labels},
                                            include_confidence=True)

                entity_id = entity["entity_id"]
                result = classification_result["intuition"]["label"]
                confidence = classification_result["intuition"]["confidence"]

                general_result["classification_results"].append({"entity_id": entity_id,
                                                                "result": result,
                                                                "confidence": confidence
                                                                })
                
            # generate the new file name
            filename = str(uuid.uuid4())[:4] + '-' + str(timestamp.strftime("%Y-%m-%d") + '-' + label_name + "-gliner2.5-decide")
            output_filepath=  Path(r"data/") / "model_outputs" / f"{filename}.json"
            output_filepath.parent.mkdir(parents=True, exist_ok=True)

            with open(output_filepath, "w", encoding="utf-8") as f:
                json.dump(general_result, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    main()