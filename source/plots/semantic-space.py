"""
This script create two 3D plots that vizualize the semantic space of uploaded texts
from the corpus. One is made with PCA dimentionality reduction, the other one
with UMAP.
"""


import sys
from pathlib import Path
import os

# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 

import pandas as pd
import umap
import argparse
import json
import numpy as np
import umap
from sklearn.decomposition import PCA
import matplotlib.pyplot as plt


def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for drawing the interaction plot")
    parser.add_argument("corpus_path",
                         help="Path to the corpus file with generated embeddings e.g. 'data/b651-2026-12-22-emb.json'")

    parser.add_argument("model_outputs_path",
                         help="Path to the results yield by the models as JSON files eg. 'data/model_outputs'.")


    args = parser.parse_args(argv) 

    # set the seed
    seed = 43


    def prepare_matrix(corpus_path: str | Path):
        """
        Loads the file with embeddings, extracts them and returns df suitable for the PCA/UMAP
        reduction. Returns data frame with data and embeddings matrix.
        """

        with open(corpus_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            df = pd.DataFrame(data)

            # take embeddings
            matrix = np.array(df["embeddings"].tolist())
            return df, matrix


    def compute_intution_rate(model_outputs_path: str | Path):
        """
        Computes how often a text was classified as intution-based for a text
        given a set of model outputs.
        """
    
        tables = []
        for file in sorted(os.listdir(model_outputs_path)):
            filename = os.fsdecode(file)

            if filename.endswith(".json"): 
                file_path = os.path.join(model_outputs_path, filename)

                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)

                    small_table = pd.DataFrame(data["classification_results"])
                    tables.append(small_table)

        df = pd.concat(tables, ignore_index=True) 
        df["is_intuition"] = df["result"] == "intuition-based"
        scores = df.groupby("entity_id")["is_intuition"].agg(share="mean", n_runs="count").reset_index()
    
        return scores


    def umap_reduce_dims(corpus_path: str | Path, metric: str = "cosine"):
        """
        Performs dimentionality reduction with UMAP. Returns dataframe with 
        reduced dimentions.
        """

        df, matrix = prepare_matrix(corpus_path=corpus_path)

        # prepare the reducer
        # I don't set seed for pararell computations
        reducer = umap.UMAP(metric=metric,
                            n_components=3,
                            compatibility_layout=True,
                            n_jobs=int(os.cpu_count()))
        

        reduced_dims = pd.DataFrame(
            reducer.fit_transform(matrix),
            columns=["umap_x", "umap_y", "umap_z"],
        )

        reduced_dims["entity_id"] = df["entity_id"].to_numpy()

        # match with normal df
        df = df.merge(reduced_dims, on="entity_id", how="left", validate="one_to_one")
        return df


    def pca_reduce_dims(corpus_path: str | Path):
        """
        Performs dimentionality reduction with PCA. Returns dataframe with 
        reduced dimentions.
        """

        df, matrix = prepare_matrix(corpus_path=corpus_path)

        pca = PCA(n_components = 3)
        pca.fit(matrix)
        data_pca = pca.transform(matrix)
        data_pca = pd.DataFrame(data_pca, columns=['pca_x','pca_y','pca_z'])

        data_pca["entity_id"] = df["entity_id"].to_numpy()

        # match with original
        df = df.merge(data_pca, on="entity_id", how="left", validate="one_to_one")
        return data_pca


    # reduce dims separately
    df_pca = pca_reduce_dims(corpus_path=args.corpus_path)
    df_umap = umap_reduce_dims(corpus_path=args.corpus_path)

    # merge
    df = df_pca.merge(df_umap, on="entity_id", how="left", validate="one_to_one")

    # how often the text was classified as
    # intuition-based
    df_scores = compute_intution_rate(args.model_outputs_path)
    df = df.merge(df_scores, on="entity_id", how="left", validate="one_to_one")

    # plot
    fig = plt.figure(figsize=(12, 5), layout="constrained")

    # two  plots sitting next to each other

    # UMAP
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    ax1.set_box_aspect(None, zoom=0.85)
    ax1.set_aspect("equal", adjustable="datalim")

    x_umap = df["umap_x"]
    y_umap = df["umap_y"]
    z_umap = df["umap_z"]
    scores = df["share"]

    points_umap = ax1.scatter(x_umap, y_umap, z_umap, c=scores, cmap="viridis",
                               vmin=0, vmax=1, depthshade=False, s=50, edgecolors="black", linewidths=0.6)
    ax1.set_title("UMAP")
    ax1.set_xlabel('UMAP 1')
    ax1.set_ylabel('UMAP 2')
    ax1.set_zlabel('UMAP 3')

    # PCA
    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    ax2.set_box_aspect(None, zoom=0.85)
    ax2.set_aspect("equal", adjustable="datalim")

    x_pca = df["pca_x"]
    y_pca = df["pca_y"]
    z_pca = df["pca_z"]
    scores = df["share"]

    points_pca = ax2.scatter(x_pca, y_pca, z_pca, c=scores, cmap="viridis",
                              vmin=0, vmax=1, depthshade=False, s=50, edgecolors="black", linewidths=0.6)
    ax2.set_title("PCA")
    ax2.set_xlabel('PCA 1')
    ax2.set_ylabel('PCA 2')
    ax2.set_zlabel('PCA 3')

    # set the legend
    fig.colorbar(points_umap, ax=[ax1, ax2], label="Share of intuition-based results", shrink=0.7)

    plt.show()


if __name__ == "__main__":
    main()

