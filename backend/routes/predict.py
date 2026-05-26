from flask import Blueprint, request, jsonify
from database import db, Movie, PredictionLog
import numpy as np

predict_bp = Blueprint('predict', __name__)

# Heuristic ML model based on patterns from your TMDB notebook
def predict_revenue(data):
    budget = float(data.get('budget', 0))
    popularity = float(data.get('popularity', 5.0))
    runtime = float(data.get('runtime', 90))
    has_collection = bool(data.get('has_collection', False))
    num_companies = int(data.get('num_production_companies', 1))
    language = data.get('original_language', 'en')
    genres = data.get('genres', '')
    release_year = int(data.get('release_year', 2020))

    # Base multiplier derived from dataset patterns
    multiplier = 3.5

    # Popularity boost (log-scaled like in notebook)
    pop_factor = 1 + (np.log1p(popularity) / 10)
    multiplier *= pop_factor

    # Collection boost (big franchises earn more)
    if has_collection:
        multiplier *= 1.75

    # English language premium
    if language == 'en':
        multiplier *= 1.30

    # Genre multipliers (action/adventure/sci-fi dominate box office)
    genre_lower = genres.lower()
    if any(g in genre_lower for g in ['action', 'adventure', 'sci-fi', 'superhero']):
        multiplier *= 1.40
    elif any(g in genre_lower for g in ['animation', 'family']):
        multiplier *= 1.25
    elif 'drama' in genre_lower and 'action' not in genre_lower:
        multiplier *= 0.85
    elif 'horror' in genre_lower:
        multiplier *= 2.0  # Horror has great ROI on low budgets
    elif 'comedy' in genre_lower:
        multiplier *= 0.95

    # Production company scale
    company_factor = 1 + (min(num_companies, 5) - 1) * 0.05
    multiplier *= company_factor

    # Runtime sweet spot (90-150 min is ideal)
    if 90 <= runtime <= 150:
        multiplier *= 1.05
    elif runtime > 180:
        multiplier *= 0.95

    # Era factor
    if release_year >= 2010:
        multiplier *= 1.15
    elif release_year < 1990:
        multiplier *= 0.70

    # Budget floor/ceiling logic
    if budget < 1_000_000:
        multiplier *= 0.6
    elif budget > 200_000_000:
        multiplier *= 1.1  # Big budget means big studio push

    predicted = budget * multiplier
    roi = ((predicted - budget) / budget) * 100 if budget > 0 else 0

    # Confidence band
    if budget > 100_000_000 and has_collection and language == 'en':
        confidence = 'High'
    elif budget > 20_000_000:
        confidence = 'Medium'
    else:
        confidence = 'Low'

    return {
        'predicted_revenue': round(predicted, 2),
        'roi': round(roi, 2),
        'multiplier': round(multiplier, 2),
        'confidence': confidence,
        'breakdown': {
            'base_budget': budget,
            'pop_factor': round(pop_factor, 3),
            'collection_bonus': '75%' if has_collection else '0%',
            'language_bonus': '30%' if language == 'en' else '0%',
        }
    }

@predict_bp.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No input data provided'}), 400

    required = ['title', 'budget']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400

    try:
        result = predict_revenue(data)

        # Save movie to DB
        movie = Movie(
            title=data['title'],
            budget=float(data['budget']),
            genres=data.get('genres', ''),
            runtime=float(data.get('runtime', 90)),
            original_language=data.get('original_language', 'en'),
            release_year=int(data.get('release_year', 2024)),
            popularity=float(data.get('popularity', 5.0)),
            has_collection=bool(data.get('has_collection', False)),
            num_production_companies=int(data.get('num_production_companies', 1)),
            predicted_revenue=result['predicted_revenue'],
        )
        db.session.add(movie)
        db.session.flush()

        log = PredictionLog(
            movie_id=movie.id,
            model_used='TMDB_Heuristic_v1',
            predicted_revenue=result['predicted_revenue'],
            roi=result['roi'],
            confidence=result['confidence'],
        )
        db.session.add(log)
        db.session.commit()

        return jsonify({
            'success': True,
            'movie_id': movie.id,
            'title': data['title'],
            **result
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@predict_bp.route('/stats', methods=['GET'])
def stats():
    total = Movie.query.count()
    avg_pred = db.session.query(db.func.avg(Movie.predicted_revenue)).scalar() or 0
    avg_budget = db.session.query(db.func.avg(Movie.budget)).scalar() or 0
    top_movie = Movie.query.order_by(Movie.predicted_revenue.desc()).first()
    return jsonify({
        'total_predictions': total,
        'avg_predicted_revenue': round(avg_pred, 2),
        'avg_budget': round(avg_budget, 2),
        'top_movie': top_movie.to_dict() if top_movie else None,
    })
