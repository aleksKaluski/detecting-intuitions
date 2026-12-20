"""
This script creates between-models confusion matrix that helps compare their independece.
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
from matplotlib.ticker import PercentFormatter
import argparse
from sklearn.metrics import confusion_matrix
from itertools import combinations
from sklearn.metrics import cohen_kappa_score


def make_col_name(intution_full_name: str, model_full_name: str):
    """
    A simple helper funtion, that simplifies names and help creare readable columns 
    for the plot.
    """

    model_name_dict = {"knowledgator/gliclass-modern-large-v3.0": "gliclass-large",
                       "fastino/GLiNER2.5-Decide": "gliner-2.5"}

    intuition_name_dict = {"test-faculty": "TF",
                           "test-seemings": "TS",
                           "test-judgments":"TJ"
                           }

    model_short_name = model_name_dict.get(model_full_name, model_full_name)
    intution_short_name = intuition_name_dict.get(intution_full_name, intution_full_name)

    return model_short_name + '-' + intution_short_name


def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for drawing the confusion matrix")
    parser.add_argument("models_output_path",
                         help="Path to the results yield by the model as JSON files eg. 'data/model_outputs'.")
    
    parser.add_argument("corpus_path",
                         help="Path to the file that keeps all the ids from the corpus")
    
    args = parser.parse_args(argv)    


    # create an empty df with file ids
    with open(args.corpus_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        ids = [elt["entity_id"] for elt in data]

        # empty ds
        df = pd.DataFrame({
            "id": ids,
        })


    # gather the data
    directory = args.models_output_path

    # sort to provide reproductibility
    for file in sorted(os.listdir(directory)):
        filename = os.fsdecode(file)

        if filename.endswith(".json"): 
            file_path = os.path.join(directory, filename)

            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

                ids = [elt["entity_id"] for elt in data.get("classification_results")]
                results = [elt["result"] for elt in data.get("classification_results")]

                # map model name
                model_name = data.get("model")
                intuition_name = data.get("label_name")

                name = make_col_name(intution_full_name=intuition_name,
                                     model_full_name=model_name)

                # dataframe
                working_df = pd.DataFrame({
                    "id": ids,
                    name: results
                    })

                df = pd.merge(df, working_df, how="left", on="id")
    

    # calculate cohen's kappa
    cols = [c for c in df.columns if c != "id"]
    # sort columns
    cols = sorted(cols, key=lambda c: (c.split("-")[-1], c))

    # make sure that columns
    # have proper names
    assert df["id"].is_unique and len(set(cols)) == len(cols)

    kappa = pd.DataFrame(1.0, index=cols, columns=cols)
    for a, b in combinations(cols, 2):
        kappa.loc[a, b] = kappa.loc[b, a] = cohen_kappa_score(df[a], df[b])

    
    # plot it
    ax = sns.heatmap(kappa,
                    cmap="vlag",
                    center=0,
                    vmin=-1,
                    vmax=1,
                    square=True,
                    linewidths=.5)
    
    ax.set_facecolor("lightgray")
    plt.xticks(rotation=45, ha="right")
    plt.title("Confusion Matrix: Models vs Prompts")
    plt.tight_layout()
    plt.show()



if __name__ == "__main__":
    main()