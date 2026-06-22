from flask import Flask, render_template, request, jsonify, session
import sys
import os
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models.recommender import HybridRecommender

app = Flask(__name__)
app.secret_key = 'movie-recommender-secret-2024'

# Initialize recommender (singleton)
recommender = HybridRecommender()

@app.route('/')
def index():
    if 'user_id' not in session:
        session['user_id'] = str(uuid.uuid4())[:8]
    movies = recommender.get_all_movies()
    genres = recommender.get_genres()
    return render_template('index.html', movies=movies, genres=genres, user_id=session['user_id'])

@app.route('/portfolio')
def portfolio():
    return render_template('portfolio.html')

@app.route('/api/recommend', methods=['POST'])
def recommend():
    data = request.json
    user_id = session.get('user_id', 'guest')
    movie_id = data.get('movie_id')
    mode = data.get('mode', 'hybrid')

    if mode == 'content' and movie_id:
        recs = recommender.content_based_recommend(int(movie_id), top_n=8)
    elif mode == 'collaborative':
        recs = recommender.collaborative_recommend(user_id, top_n=8)
    else:
        recs = recommender.hybrid_recommend(user_id, int(movie_id) if movie_id else None, top_n=8)

    return jsonify({'recommendations': recs, 'user_id': user_id})

@app.route('/api/rate', methods=['POST'])
def rate():
    data = request.json
    user_id = session.get('user_id', 'guest')
    movie_id = int(data.get('movie_id'))
    rating = float(data.get('rating'))

    if not (1 <= rating <= 5):
        return jsonify({'error': 'Rating must be 1-5'}), 400

    recommender.add_rating(user_id, movie_id, rating)
    return jsonify({'success': True, 'message': f'Rating {rating} saved!'})

@app.route('/api/my-ratings')
def my_ratings():
    user_id = session.get('user_id', 'guest')
    ratings = recommender.get_user_ratings(user_id)
    return jsonify({'ratings': ratings})

@app.route('/api/genre/<genre>')
def by_genre(genre):
    movies = recommender.get_movies_by_genre(genre)
    return jsonify({'movies': movies})

@app.route('/api/movies')
def all_movies():
    movies = recommender.get_all_movies()
    return jsonify({'movies': movies})

if __name__ == '__main__':
    print("🎬 Movie Recommender System Starting...")
    print("📡 Open: http://localhost:5000")
    print("📋 Portfolio: http://localhost:5000/portfolio")
    app.run(debug=True, port=5000)
