// ===== CineMatch App JS =====

let currentMode = 'hybrid';
const userRatings = {};

// ===== ALGORITHM TABS =====
document.querySelectorAll('.algo-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.algo-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.algo-card').forEach(c => c.classList.remove('active'));
    tab.classList.add('active');
    currentMode = tab.dataset.mode;
    const card = document.querySelector(`.algo-card[data-mode="${currentMode}"]`);
    if (card) card.classList.add('active');
  });
});

// ===== GET RECOMMENDATIONS =====
document.getElementById('get-recs-btn').addEventListener('click', async () => {
  const movieId = document.getElementById('base-movie').value;
  const btn = document.getElementById('get-recs-btn');
  const grid = document.getElementById('recommendations-grid');
  const empty = document.getElementById('rec-empty');

  btn.textContent = 'Generating...';
  btn.disabled = true;

  try {
    const res = await fetch('/api/recommend', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ movie_id: movieId || null, mode: currentMode })
    });
    const data = await res.json();
    const recs = data.recommendations;

    grid.innerHTML = '';
    if (!recs || recs.length === 0) {
      grid.classList.add('hidden');
      empty.classList.remove('hidden');
    } else {
      empty.classList.add('hidden');
      grid.classList.remove('hidden');
      recs.forEach(movie => {
        grid.appendChild(createMovieCard(movie, true));
      });
      grid.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  } catch (err) {
    showToast('Error fetching recommendations');
  }

  btn.textContent = 'Generate Recommendations →';
  btn.disabled = false;
});

// ===== CREATE MOVIE CARD =====
function createMovieCard(movie, isRec = false) {
  const card = document.createElement('div');
  card.className = 'movie-card';

  const genres = movie.genres ? movie.genres.split('|') : [];
  const genreTags = genres.map(g => `<span class="genre-tag">${g}</span>`).join('');

  const score = movie.hybrid_score || movie.similarity_score || movie.cf_score || '';
  const method = movie.method || '';
  const recInfo = isRec && score
    ? `<div class="rec-score">Score: ${score}</div><div class="rec-method">${method}</div>`
    : '';

  card.innerHTML = `
    <div class="movie-poster">
      <span class="movie-emoji">🎬</span>
      <div class="movie-rating-badge">⭐ ${movie.rating}</div>
    </div>
    <div class="movie-info">
      <h3 class="movie-title">${movie.title}</h3>
      <p class="movie-year">${movie.year}</p>
      <div class="genre-tags">${genreTags}</div>
      ${recInfo}
      <div class="movie-actions">
        <div class="star-rating" data-movie-id="${movie.movie_id}">
          ${[1,2,3,4,5].map(i => `<button class="star" data-value="${i}">★</button>`).join('')}
        </div>
        <span class="rated-label hidden">✓ Rated</span>
      </div>
    </div>
  `;

  initStarRating(card.querySelector('.star-rating'));
  return card;
}

// ===== STAR RATING =====
function initStarRating(container) {
  const stars = container.querySelectorAll('.star');
  const movieId = parseInt(container.dataset.movieId);

  // Restore previous rating
  if (userRatings[movieId]) {
    highlightStars(stars, userRatings[movieId]);
    const label = container.nextElementSibling;
    if (label) label.classList.remove('hidden');
  }

  stars.forEach((star, idx) => {
    star.addEventListener('mouseenter', () => highlightStars(stars, idx + 1));
    star.addEventListener('mouseleave', () => highlightStars(stars, userRatings[movieId] || 0));
    star.addEventListener('click', () => submitRating(movieId, idx + 1, stars, container));
  });
}

function highlightStars(stars, count) {
  stars.forEach((s, i) => {
    s.classList.toggle('active', i < count);
  });
}

async function submitRating(movieId, rating, stars, container) {
  try {
    const res = await fetch('/api/rate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ movie_id: movieId, rating })
    });
    const data = await res.json();
    if (data.success) {
      userRatings[movieId] = rating;
      highlightStars(stars, rating);
      const label = container.nextElementSibling;
      if (label) label.classList.remove('hidden');
      showToast(`⭐ Rated ${rating}/5 — taste profile updated!`);

      // Also update all other cards with same movie
      document.querySelectorAll(`.star-rating[data-movie-id="${movieId}"]`).forEach(c => {
        if (c !== container) {
          const s = c.querySelectorAll('.star');
          highlightStars(s, rating);
          const l = c.nextElementSibling;
          if (l) l.classList.remove('hidden');
        }
      });
    }
  } catch (err) {
    showToast('Failed to save rating');
  }
}

// Initialize all star ratings on page
document.querySelectorAll('.star-rating').forEach(initStarRating);

// ===== GENRE FILTER =====
document.querySelectorAll('.genre-pill').forEach(pill => {
  pill.addEventListener('click', async () => {
    document.querySelectorAll('.genre-pill').forEach(p => p.classList.remove('active'));
    pill.classList.add('active');
    const genre = pill.dataset.genre;
    const grid = document.getElementById('movies-grid');

    if (genre === 'all') {
      grid.querySelectorAll('.movie-card').forEach(c => c.style.display = '');
      return;
    }

    try {
      const res = await fetch(`/api/genre/${genre}`);
      const data = await res.json();
      const movieIds = new Set(data.movies.map(m => m.movie_id));

      grid.querySelectorAll('.movie-card').forEach(card => {
        const genres = card.dataset.genres || '';
        card.style.display = genres.includes(genre) ? '' : 'none';
      });
    } catch (err) {
      // Fallback: filter client-side
      grid.querySelectorAll('.movie-card').forEach(card => {
        const genres = card.dataset.genres || '';
        card.style.display = genres.includes(genre) ? '' : 'none';
      });
    }
  });
});

// ===== SEARCH =====
document.getElementById('search-input').addEventListener('input', (e) => {
  const query = e.target.value.toLowerCase().trim();
  document.querySelectorAll('#movies-grid .movie-card').forEach(card => {
    const title = card.dataset.title || '';
    card.style.display = !query || title.includes(query) ? '' : 'none';
  });
});

// ===== MY RATINGS =====
document.getElementById('load-ratings-btn').addEventListener('click', async () => {
  try {
    const res = await fetch('/api/my-ratings');
    const data = await res.json();
    const list = document.getElementById('ratings-list');
    list.innerHTML = '';

    if (!data.ratings || data.ratings.length === 0) {
      list.innerHTML = '<p class="placeholder-text">No ratings yet. Rate some movies first!</p>';
      return;
    }

    data.ratings.forEach(r => {
      const stars = '★'.repeat(r.user_rating) + '☆'.repeat(5 - r.user_rating);
      const item = document.createElement('div');
      item.className = 'rating-item';
      item.innerHTML = `
        <div class="rating-movie-info">
          <span class="rating-movie-title">${r.title} (${r.year})</span>
          <span class="rating-movie-genre">${r.genres.replace(/\|/g, ' · ')}</span>
        </div>
        <div class="rating-stars">${stars} <span style="color:var(--text-muted);font-size:0.8rem">${r.user_rating}/5</span></div>
      `;
      list.appendChild(item);
    });
  } catch (err) {
    showToast('Error loading ratings');
  }
});

// ===== TOAST =====
function showToast(msg) {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.classList.remove('hidden');
  setTimeout(() => toast.classList.add('hidden'), 3000);
}
