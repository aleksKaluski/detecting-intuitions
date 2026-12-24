import sys
from pathlib import Path
import os

# resolves imports and files
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))   
os.chdir(ROOT) 


import pandas as pd
import time
import umap
import argparse
import json
import numpy as np
import umap
from sklearn.decomposition import PCA


def main(argv=None):
    parser = argparse.ArgumentParser(description="Arguments for drawing the interaction plot")
    parser.add_argument("corpus_path",
                         help="Path to the results yield by the model as JSON files eg. 'data/model_outputs'.")

    args = parser.parse_args(argv) 

    # set the seed for reduction
    seed = 43


    def prepare_matrix(coprus_path: str | Path):
        """
        Loads the file with embeddings, extracts them and returns df suitable for the PCA/UMAP
        reduction. Returns data frame with data and embeddings matrix.
        """

        with open(args.corpus_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            df = pd.DataFrame(data)

            # take embeddings
            matrix = np.array(df["embeddings"].tolist())
            return df, matrix


    def umap_reduce_dims(corpus_path: str | Path, metric: str = "cosine"):
        """
        Performs dimentionality reduction with UMAP. Returns dataframe with 
        reduced dimentions.
        """

        df, matrix = prepare_matrix(coprus_path=corpus_path)

        # prepare the reducer
        # I don't set seed for pararell computations
        reducer = umap.UMAP(metric=metric,
                            n_components=3,
                            compatibility_layout=True,
                            n_jobs=int(os.cpu_count()))
        
        reduced_dims = reducer.fit_transform(matrix)


        reduced_dims = pd.DataFrame(
            reducer.fit_transform(matrix),
            columns=["umap_x", "umap_y", "umap_z"],
        )

        reduced_dims["entity_id"] = df["entity_id"].to_numpy()

        df = df.merge(reduced_dims, on="entity_id", how="left", validate="one_to_one")
        return df


    def pca_reduce_dims(corpus_path: str | Path, metric: str = "cosine"):
        pass
        # prepare_matrix(coprus_path=args.corpus_path)









if __name__ == "__main__":
    main()









# def reduce_dimentionality_umap(df_vectors: pd.DataFrame,
#                                df_normal: pd.DataFrame,
#                                seed: int = 43,
#                                dmeasure: str = 'euclidean',
#                                rdims: int = 4,
#                                min_dist: float = 0.01,
#                                neighbors: int = 25) -> pd.DataFrame:


    
#     print(f"\nUMAP dimensionality reduction to {rdims} dimensions with '{dmeasure}' distance measure.")
#     start_time = time.time()

#     # random seed
#     rs = seed
#     reducer = umap.UMAP(
#         n_neighbors=neighbors,
#         min_dist=min_dist,
#         n_components=rdims,
#         random_state=rs,
#         n_jobs=2)

#     df_normal = df_normal.reset_index(drop=True)
#     df_vectors = df_vectors.reset_index(drop=True)
#     # matrix with our vectors
#     embeding_matrix = reducer.fit_transform(df_vectors)

#     # comvert embeding_matrix to a df,
#     # then merge it with basic df
#     embedded_dict = {}
#     for i in range(0, embeding_matrix.shape[1]):
#         embedded_dict[f"Dim {i + 1}"] = embeding_matrix[:, i]

#     dfe = pd.DataFrame(embedded_dict, index=df_normal.index)
#     del (embedded_dict)
#     projected = df_normal.join(dfe)

#     end_time = time.time()
#     elapsed_time = end_time - start_time
#     print(f"Dimentionality reduction done in: {elapsed_time:.2f} seconds")
#     return projected
