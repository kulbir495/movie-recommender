import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler
import os

class HybridRecommender:
    """
    Hybrid Movie Recommendation System
    Combines:
    1. Content-Based Filtering (genre similarity using TF-IDF + Cosine Similarity)
    2. Collaborative Filtering (user ratings matrix factorization style)
    """

    def __init__(self):
        self.movies_df = None
        self.content_sim_matrix = None
        self.tfidf_vectorizer = TfidfVectorizer(tokenizer=lambda x: x.split('|'), lowercase=False)
        self.scaler = MinMaxScaler()
        self.user_ratings = {}  # In-memory user ratings store
        self._load_data()
        self._build_content_model()

    def _load_data(self):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_path = os.path.join(base_dir, 'data', 'movies.csv')
        self.movies_df = pd.read_csv(data_path)
        self.movies_df['genres_clean'] = self.movies_df['genres'].str.replace('|', ' ', regex=False)

    def _build_content_model(self):
        """Build TF-IDF matrix on genres for content-based filtering"""
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(self.movies_df['genres'])
        self.content_sim_matrix = cosine_similarity(tfidf_matrix, tfidf_matrix)

    def content_based_recommend(self, movie_id, top_n=10):
        """Recommend based on genre similarity"""
        try:
            idx = self.movies_df[self.movies_df['movie_id'] == movie_id].index[0]
        except IndexError:
            return []

        sim_scores = list(enumerate(self.content_sim_matrix[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = [s for s in sim_scores if s[0] != idx][:top_n]

        movie_indices = [s[0] for s in sim_scores]
        result = self.movies_df.iloc[movie_indices].copy()
        result['similarity_score'] = [round(s[1] * 100, 1) for s in sim_scores]
        return result.to_dict('records')

    def collaborative_recommend(self, user_id, top_n=10):
        """Recommend based on user ratings using item-based collaborative filtering"""
        if user_id not in self.user_ratings or not self.user_ratings[user_id]:
            return []

        rated = self.user_ratings[user_id]
        rated_movie_ids = set(rated.keys())

        # Get movies rated highly by user (>= 4 stars)
        liked_movies = [mid for mid, r in rated.items() if r >= 4]

        if not liked_movies:
            return []

        # Aggregate similarity scores from all liked movies
        score_accumulator = {}
        for liked_id in liked_movies:
            try:
                idx = self.movies_df[self.movies_df['movie_id'] == liked_id].index[0]
            except IndexError:
                continue
            sim_scores = list(enumerate(self.content_sim_matrix[idx]))
            for i, score in sim_scores:
                mid = self.movies_df.iloc[i]['movie_id']
                if mid not in rated_movie_ids:
                    score_accumulator[mid] = score_accumulator.get(mid, 0) + score

        if not score_accumulator:
            return []

        sorted_movies = sorted(score_accumulator.items(), key=lambda x: x[1], reverse=True)[:top_n]

        results = []
        for mid, score in sorted_movies:
            row = self.movies_df[self.movies_df['movie_id'] == mid]
            if not row.empty:
                rec = row.iloc[0].to_dict()
                rec['cf_score'] = round(score * 100, 1)
                results.append(rec)

        return results

    def hybrid_recommend(self, user_id, movie_id=None, top_n=10):
        """
        Hybrid: Blend content-based + collaborative filtering
        Weights: 40% content, 60% collaborative (if user has ratings)
        """
        content_weight = 0.4
        collab_weight = 0.6

        has_ratings = (user_id in self.user_ratings and len(self.user_ratings[user_id]) >= 2)

        if not has_ratings:
            # Fall back to pure content-based
            if movie_id:
                recs = self.content_based_recommend(movie_id, top_n * 2)
                for r in recs:
                    r['hybrid_score'] = round(r['similarity_score'], 1)
                    r['method'] = 'Content-Based'
                return recs[:top_n]
            else:
                # Return top-rated movies
                top = self.movies_df.nlargest(top_n, 'rating').copy()
                top['hybrid_score'] = top['rating'] * 10
                top['method'] = 'Top Rated'
                return top.to_dict('records')

        # Build score map
        score_map = {}

        if movie_id:
            content_recs = self.content_based_recommend(movie_id, top_n * 2)
            for r in content_recs:
                mid = r['movie_id']
                score_map[mid] = score_map.get(mid, 0) + content_weight * r['similarity_score']

        collab_recs = self.collaborative_recommend(user_id, top_n * 2)
        for r in collab_recs:
            mid = r['movie_id']
            score_map[mid] = score_map.get(mid, 0) + collab_weight * r.get('cf_score', 0)

        # Exclude already rated
        rated_ids = set(self.user_ratings.get(user_id, {}).keys())
        score_map = {k: v for k, v in score_map.items() if k not in rated_ids}

        sorted_movies = sorted(score_map.items(), key=lambda x: x[1], reverse=True)[:top_n]

        results = []
        for mid, score in sorted_movies:
            row = self.movies_df[self.movies_df['movie_id'] == mid]
            if not row.empty:
                rec = row.iloc[0].to_dict()
                rec['hybrid_score'] = round(score, 1)
                rec['method'] = 'Hybrid'
                results.append(rec)

        return results

    def add_rating(self, user_id, movie_id, rating):
        """Add or update a user rating"""
        if user_id not in self.user_ratings:
            self.user_ratings[user_id] = {}
        self.user_ratings[user_id][movie_id] = rating
        return True

    def get_user_ratings(self, user_id):
        """Get all ratings by a user with movie details"""
        if user_id not in self.user_ratings:
            return []
        results = []
        for mid, rating in self.user_ratings[user_id].items():
            row = self.movies_df[self.movies_df['movie_id'] == mid]
            if not row.empty:
                rec = row.iloc[0].to_dict()
                rec['user_rating'] = rating
                results.append(rec)
        return results

    def get_all_movies(self):
        return self.movies_df.to_dict('records')

    def get_genres(self):
        all_genres = set()
        for genres in self.movies_df['genres']:
            for g in genres.split('|'):
                all_genres.add(g)
        return sorted(list(all_genres))

    def get_movies_by_genre(self, genre):
        mask = self.movies_df['genres'].str.contains(genre, na=False)
        return self.movies_df[mask].nlargest(20, 'rating').to_dict('records')
