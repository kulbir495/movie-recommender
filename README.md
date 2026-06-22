# 🎬 CineMatch — Hybrid Movie Recommendation System

> Internship Project | Python · Flask · scikit-learn · Machine Learning

---

## 📌 Project Overview

CineMatch is a production-ready movie recommendation system that implements a **Hybrid ML approach** combining:

1. **Content-Based Filtering** — TF-IDF vectorization on genres + Cosine Similarity
2. **Collaborative Filtering** — Item-based similarity from user rating profiles
3. **Hybrid Engine** — Weighted blend (40% content + 60% collaborative)

---

## 🗂️ Project Structure

```
movie-recommender/
│
├── app.py                  # Flask application + REST API routes
├── requirements.txt        # Python dependencies
│
├── models/
│   └── recommender.py     # HybridRecommender ML class
│
├── data/
│   └── movies.csv         # Dataset: 50+ movies with genres & ratings
│
├── templates/
│   ├── index.html         # Main app UI
│   └── portfolio.html     # Developer portfolio page
│
└── static/
    ├── css/
    │   ├── style.css      # App styles (dark cinematic theme)
    │   └── portfolio.css  # Portfolio styles
    └── js/
        └── app.js         # Frontend JavaScript
```

---

## ⚙️ Setup & Run

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the App
```bash
python app.py
```

### Step 3: Open in Browser
- **App:** http://localhost:5000
- **Portfolio:** http://localhost:5000/portfolio

---

## 🧠 How the ML Works

### Content-Based Filtering
```python
# 1. TF-IDF Vectorization on genres
tfidf = TfidfVectorizer(tokenizer=lambda x: x.split('|'))
tfidf_matrix = tfidf.fit_transform(movies_df['genres'])

# 2. Cosine Similarity Matrix
sim_matrix = cosine_similarity(tfidf_matrix)

# 3. Get top-N similar movies
sim_scores = sorted(enumerate(sim_matrix[movie_idx]), key=lambda x: x[1], reverse=True)
```

### Collaborative Filtering
```python
# Based on user's highly-rated movies (>= 4 stars)
# Aggregates similarity scores from all liked movies
# Excludes already-rated movies from recommendations
```

### Hybrid Blend
```python
hybrid_score = (0.4 * content_score) + (0.6 * collaborative_score)
# Falls back to pure content-based if user has < 2 ratings
```

---

## 🔗 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/recommend` | Get recommendations (hybrid/content/collaborative) |
| POST | `/api/rate` | Rate a movie (1-5 stars) |
| GET | `/api/my-ratings` | Get user's rating history |
| GET | `/api/genre/<genre>` | Filter movies by genre |
| GET | `/api/movies` | Get all movies |

### Example API Call
```bash
curl -X POST http://localhost:5000/api/recommend \
  -H "Content-Type: application/json" \
  -d '{"movie_id": 1, "mode": "hybrid"}'
```

---

## 📊 Dataset

- **50+ movies** spanning 1972–2020
- **Features:** title, genres (multi-label), year, IMDB rating, vote count
- **Genres covered:** Action, Drama, Sci-Fi, Crime, Thriller, Comedy, Horror, Romance, Animation, Biography, History, War, Western, Music, Mystery

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.x, Flask |
| ML | scikit-learn (TF-IDF, Cosine Similarity) |
| Data | Pandas, NumPy |
| Frontend | HTML5, CSS3, Vanilla JS |
| Dataset | Custom CSV (50+ movies) |

---

## 👨‍💻 Author

Built for internship demonstration purposes.  
Demonstrates: REST API design, ML algorithm implementation, full-stack integration.
