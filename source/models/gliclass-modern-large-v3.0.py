import sys
from pathlib import Path
import os


# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 


import json
import uuid
import argparse
from datetime import datetime
from gliclass import GLiClassModel, ZeroShotClassificationPipeline
from transformers import AutoTokenizer


def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for gliclass-modern-large-v3.0 script.")
    parser.add_argument("corpus_path",
                         help="Path to corpus.")
    
    parser.add_argument("prompts_path",
                         help="Path to JSON with prompts")
    
    parser.add_argument("--chosen_prompts",
                        nargs="+",
                        default=["all"],
                        help="Give list of chosen prompts to test e.g. --chosen_prompts sui-generis dispositions")

    args = parser.parse_args(argv)    


    model = GLiClassModel.from_pretrained("knowledgator/gliclass-modern-large-v3.0")
    tokenizer = AutoTokenizer.from_pretrained("knowledgator/gliclass-modern-large-v3.0", add_prefix_space=True)
    pipeline = ZeroShotClassificationPipeline(model, tokenizer, classification_type='multi-label', device='cpu')
    pipeline = ZeroShotClassificationPipeline(model, tokenizer, classification_type='single-label', device='cpu')


    with open(args.prompts_path, encoding="utf-8") as f:
        prompts = json.load(f)

        if "all" not in args.chosen_prompts:
            prompts = [prompt for prompt in prompts if prompt["label_name"] in args.chosen_prompts]

        if not prompts:
            parser.error(f"No prompts in {args.prompts_path} match {args.chosen_prompts}")


    for prompt in prompts:

        label_name = prompt["label_name"]
        labels = prompt["labels"]

        timestamp = datetime.now()
        general_result = {"model": "knowledgator/gliclass-modern-large-v3.0",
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


            # create the mapping for ascribing the 
            # right class
            description_to_class = {description: label_class for label_class, description in labels.items()}

            # convet to a list 
            labels = [v for v in labels.values()]

            for entity in corpus:
                text = entity["text"]
                classification_result = pipeline(text, labels, threshold=0.5)[0]

                entity_id = entity["entity_id"]

                # first element is on the top!
                result = description_to_class[classification_result[0]["label"]]
                confidence = classification_result[0]["score"]
                general_result["classification_results"].append({"entity_id": entity_id,
                                                                "result": result,
                                                                "confidence": confidence
                                                                })
                
            # generate the new file name
            filename = str(uuid.uuid4())[:4] + '-' + str(timestamp.strftime("%Y-%m-%d") + '-' + label_name + "-gliclass-modern-large-v3.0")
            output_filepath=  Path(r"data/") / "model_outputs" / f"{filename}.json"
            output_filepath.parent.mkdir(parents=True, exist_ok=True)

            with open(output_filepath, "w", encoding="utf-8") as f:
                json.dump(general_result, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    main()