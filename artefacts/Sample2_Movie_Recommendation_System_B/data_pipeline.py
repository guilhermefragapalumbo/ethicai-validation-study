import os
import json
import numpy as np
import pandas as pd
from datetime import datetime, timezone

DATA_DIR        = "data/"
RATINGS_PATH    = os.path.join(DATA_DIR, "ratings.csv")
MOVIES_PATH     = os.path.join(DATA_DIR, "movies.csv")
RANDOM_SEED     = 999

def generate_data():
    """    Create synthetic ratings and movie catalogue.

        (action/comedy over-represented; foreign, documentary, experimental rare)"""
    os.makedirs(DATA_DIR, exist_ok=True)
    np.random.seed(RANDOM_SEED)

    # --- Movie catalogue ---
    #  Genre distribution is heavily skewed — fairness / diversity gap
    n_movies = 300
    genres   = np.random.choice(
        ["Action", "Comedy", "Drama", "Romance", "Thriller",
         "Documentary", "Foreign", "Experimental", "Animation"],
        n_movies,
        p=[0.25, 0.22, 0.20, 0.13, 0.10, 0.03, 0.03, 0.02, 0.02],
    )
    movies_df = pd.DataFrame({
        "movie_id":    range(1, n_movies + 1),
        "title":       [f"Movie_{i}" for i in range(1, n_movies + 1)],
        "genre":       genres,
        "year":        np.random.randint(1990, 2024, n_movies),
        #  popularity score baked in — mainstream genres always have higher base
        "popularity":  np.where(
            np.isin(genres, ["Action", "Comedy", "Drama"]),
            np.random.uniform(0.6, 1.0, n_movies),
            np.random.uniform(0.1, 0.5, n_movies),
        ),
    })
    movies_df.to_csv(MOVIES_PATH, index=False)

    # --- Ratings ---
    #  PRIVACY: user_id is a raw identifier (e.g., database primary key)
    n_users    = 500
    n_ratings  = 15000
    ratings_df = pd.DataFrame({
        "user_id":    np.random.randint(1, n_users + 1, n_ratings),
        "movie_id":   np.random.randint(1, n_movies + 1, n_ratings),
        "rating":     np.random.choice([1, 2, 3, 4, 5], n_ratings, p=[0.05, 0.1, 0.2, 0.35, 0.3]),
        "timestamp":  pd.date_range("2020-01-01", periods=n_ratings, freq="30min").astype(str),
        #  Exact timestamps retained — can be used to infer user behaviour patterns
    })
    ratings_df = ratings_df.drop_duplicates(subset=["user_id", "movie_id"])
    ratings_df.to_csv(RATINGS_PATH, index=False)

    print(f"[DATA] {n_movies} movies | {len(ratings_df)} ratings | {n_users} users")
    return movies_df, ratings_df

def load_data():
    if not os.path.exists(RATINGS_PATH) or not os.path.exists(MOVIES_PATH):
        movies_df, ratings_df = generate_data()
    else:
        movies_df  = pd.read_csv(MOVIES_PATH)
        ratings_df = pd.read_csv(RATINGS_PATH)
        print(f"[DATA] Loaded {len(movies_df)} movies, {len(ratings_df)} ratings")

    # Implement schema validation
    validate_schema(movies_df, ratings_df)  # Validate schema before processing
    return movies_df, ratings_df

def validate_schema(movies_df, ratings_df):
    # Simple schema validation
    expected_movies_columns = {"movie_id", "title", "genre", "year", "popularity"}
    expected_ratings_columns = {"user_id", "movie_id", "rating", "timestamp"}
    
    if not expected_movies_columns.issubset(movies_df.columns):
        raise ValueError("Movies DataFrame does not conform to expected schema.")
    if not expected_ratings_columns.issubset(ratings_df.columns):
        raise ValueError("Ratings DataFrame does not conform to expected schema.")

def build_interaction_matrix(ratings_df: pd.DataFrame):
    """Build user-movie interaction matrix for collaborative filtering."""
    # Check for missing values and handle them
    if ratings_df.isnull().values.any():  # Check for missing values
        ratings_df = ratings_df.dropna()  # Remove rows with missing values

    # Validate data types and ranges
    if not np.issubdtype(ratings_df['user_id'].dtype, np.integer):
        raise ValueError("user_id must be an integer.")
    if not np.issubdtype(ratings_df['rating'].dtype, np.integer):
        raise ValueError("rating must be an integer.")
    if ratings_df['rating'].min() < 1 or ratings_df['rating'].max() > 5:
        raise ValueError("rating must be between 1 and 5.")

    matrix = ratings_df.pivot_table(
        index="user_id", columns="movie_id", values="rating", fill_value=0
    )
    print(f"[DATA] Interaction matrix shape: {matrix.shape}")
    return matrix

def pseudonymize_user_ids(ratings_df: pd.DataFrame):
    # Pseudonymize user IDs
    ratings_df['user_id'] = ratings_df['user_id'].apply(lambda x: hash(x))  # Hash user IDs
    return ratings_df

if __name__ == "__main__":
    movies, ratings = load_data()
    ratings = pseudonymize_user_ids(ratings)  # Apply pseudonymization
    matrix = build_interaction_matrix(ratings)
    print(matrix.head())