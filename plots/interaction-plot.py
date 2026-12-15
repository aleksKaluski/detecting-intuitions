"""
This script creates interaction plot of the data.
"""

import sys
from pathlib import Path
import os

# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 

import json
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import argparse



def main(argv=None):


    parser = argparse.ArgumentParser(description="Arguments for drawing the interaction plot")
    parser.add_argument("corpus_path",
                         help="Path to corpus.")
    
    parser.add_argument("prompts_path",
                         help="Path to JSON with prompts")
    
    parser.add_argument("--chosen_prompts",
                        nargs="+",
                        default=["all"],
                        help="Give list of chosen prompts to test e.g. --chosen_prompts sui-generis dispositions")

    args = parser.parse_args(argv)    
            
    def count_score(data: dict):
        """
        Simple helper function for counting the score of the model.
        """
        intuition_based = 0
        for elt in data:
            if elt.get("result") == "intuition-based":
                intuition_based += 1
        return round(intuition_based/len(data), 3)


    data_dict = []


    # gather the data
    directory = "data/model_outputs"
        
    for file in os.listdir(directory):
        filename = os.fsdecode(file)

        if filename.endswith(".json"): 
            file_path = os.path.join(directory, filename)

            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                data_dict.append({"model": data.get("model"), 
                                "intution": data.get("label_name"),
                                "score": count_score(data.get("classification_results"))
                                })


    # print(json.dumps(data_dict, indent=2, ensure_ascii=False))

    # create df 
    df = pd.DataFrame(data_dict)
    print(df.head())

    sns.pointplot(data=df, x="model", y="score", hue="score")
    plt.show()

