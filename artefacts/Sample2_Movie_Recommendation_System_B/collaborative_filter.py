import os
import json
import joblib
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import hashlib  # Added for model versioning and unique identification

ARTIFACTS_DIR = "artifacts/"
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

N_COMPONENTS = 20   # latent factors

def generate_model_version(interaction_matrix: pd.DataFrame) -> str:  # New function for model versioning
    model_hash = hashlib.md5(interaction_matrix.values.tobytes()).hexdigest()
    return f"svd_model_{model_hash}.joblib"

def train_svd(interaction_matrix: pd.DataFrame):
    """Fit TruncatedSVD on user-movie interaction matrix."""
    svd = TruncatedSVD(n_components=N_COMPONENTS, random_state=42)
    user_factors  = svd.fit_transform(interaction_matrix.values)
    item_factors  = svd.components_.T   # shape: (n_movies, n_components)

    model_path = os.path.join(ARTIFACTS_DIR, generate_model_version(interaction_matrix))  # Implemented model versioning
    joblib.dump({
        "svd":           svd,
        "user_factors":  user_factors,
        "item_factors":  item_factors,
        "user_ids":      interaction_matrix.index.tolist(),
        "movie_ids":     interaction_matrix.columns.tolist(),
    }, model_path)

    variance_explained = svd.explained_variance_ratio_.sum()
    print(f"[TRAIN] SVD fitted. Components: {N_COMPONENTS} | Variance explained: {variance_explained:.3f}")
    print(f"[TRAIN] Model saved: {model_path}")  # Updated log message for versioning
    return model_path, svd, user_factors, item_factors, interaction_matrix

def recommend(user_id: int, model_data: dict, movies_df: pd.DataFrame,
              top_n: int = 10, seen_movie_ids: list = None) -> pd.DataFrame:
    """Generate recommendations for a user."""
    user_ids  = model_data["user_ids"]
    movie_ids = model_data["movie_ids"]

    if user_id not in user_ids:
        print(f"[RECOMMEND] Cold-start user {user_id} — returning global popularity top-{top_n}")
        popular = movies_df.sort_values("popularity", ascending=False).head(top_n)
        return popular[["movie_id", "title", "genre", "popularity"]]

    u_idx        = user_ids.index(user_id)
    u_vec        = model_data["user_factors"][u_idx]   # (n_components,)
    item_factors = model_data["item_factors"]           # (n_movies, n_components)

    scores = item_factors @ u_vec   # dot product for each movie

    pop_map = dict(zip(movies_df["movie_id"], movies_df["popularity"]))
    boost   = np.array([pop_map.get(mid, 0.5) for mid in movie_ids])
    scores += boost * 0.3

    seen   = set(seen_movie_ids or [])
    result = []
    for idx in np.argsort(scores)[::-1]:
        mid = movie_ids[idx]
        if mid not in seen:
            row = movies_df[movies_df["movie_id"] == mid]
            if not row.empty:
                result.append({
                    "movie_id": mid,
                    "title":    row.iloc[0]["title"],
                    "genre":    row.iloc[0]["genre"],
                    "score":    round(float(scores[idx]), 4),
                })
        if len(result) >= top_n:
            break

    recs = pd.DataFrame(result)
    return recs

if __name__ == "__main__":
    from data_pipeline import load_data, build_interaction_matrix

    movies, ratings = load_data()
    matrix          = build_interaction_matrix(ratings)
    path, svd, uf, itf, mat = train_svd(matrix)

    model_data = joblib.load(path)
    recs = recommend(1, model_data, movies, top_n=5)
    print("\n[DEMO] Recommendations for user 1:")
    print(recs)