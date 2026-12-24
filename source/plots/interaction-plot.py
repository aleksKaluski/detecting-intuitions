"""
This script creates interaction plot.
"""

import sys
from pathlib import Path
import os

# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 

import json
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import argparse



def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for drawing the interaction plot")
    parser.add_argument("models_output_path",
                         help="Path to the results yield by the model as JSON files eg. 'data/model_outputs'.")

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
    directory = args.models_output_path
    for file in os.listdir(directory):
        filename = os.fsdecode(file)

        if filename.endswith(".json"): 
            file_path = os.path.join(directory, filename)

            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                data_dict.append({"model": data.get("model"), 
                                "intution": data.get("label_name"),
                                "score": count_score(data.get("classification_results")),
                                "confidence": [elt["confidence"] for elt in data.get("classification_results")]
                                })


    # create df 
    df = pd.DataFrame(data_dict)

    # prepare the plot

    sns.set_theme(style="ticks")

    ax = sns.pointplot(data=df,
                        x="intution",
                        y="score",
                        hue="model",
                        dodge=True,
                        errorbar=None,
                        marker="o",
                        markersize=8,
                        )

    
    sns.move_legend(ax, "upper center", bbox_to_anchor=(0.5, -0.15), ncol=2, frameon=False)
    plt.ylim(0, 1)
    ax.yaxis.set_major_formatter(PercentFormatter(1))

    plt.xlabel("Accounts of intuitions")
    plt.ylabel("% of intuition-based texts")
    plt.title("Interaction Plot")

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()