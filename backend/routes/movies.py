from flask import Blueprint, request, jsonify
from database import db, Movie

movies_bp = Blueprint('movies', __name__)

@movies_bp.route('/movies', methods=['GET'])
def get_movies():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '')
    sort_by = request.args.get('sort_by', 'created_at')
    order = request.args.get('order', 'desc')

    query = Movie.query
    if search:
        query = query.filter(Movie.title.ilike(f'%{search}%'))

    sort_col = getattr(Movie, sort_by, Movie.created_at)
    if order == 'desc':
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    return jsonify({
        'movies': [m.to_dict() for m in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page,
    })

@movies_bp.route('/movies/<int:movie_id>', methods=['GET'])
def get_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    return jsonify(movie.to_dict())

@movies_bp.route('/movies/<int:movie_id>', methods=['DELETE'])
def delete_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    db.session.delete(movie)
    db.session.commit()
    return jsonify({'success': True, 'message': f'Movie {movie_id} deleted'})

@movies_bp.route('/movies/top', methods=['GET'])
def top_movies():
    limit = request.args.get('limit', 5, type=int)
    movies = Movie.query.filter(Movie.predicted_revenue.isnot(None))\
                        .order_by(Movie.predicted_revenue.desc())\
                        .limit(limit).all()
    return jsonify([m.to_dict() for m in movies])

@movies_bp.route('/movies/genre-stats', methods=['GET'])
def genre_stats():
    movies = Movie.query.filter(Movie.predicted_revenue.isnot(None)).all()
    genre_map = {}
    for m in movies:
        if not m.genres:
            continue
        for g in m.genres.split(','):
            g = g.strip()
            if g not in genre_map:
                genre_map[g] = {'count': 0, 'total_revenue': 0, 'total_budget': 0}
            genre_map[g]['count'] += 1
            genre_map[g]['total_revenue'] += m.predicted_revenue or 0
            genre_map[g]['total_budget'] += m.budget or 0
    result = []
    for genre, data in genre_map.items():
        avg_rev = data['total_revenue'] / data['count'] if data['count'] else 0
        result.append({'genre': genre, 'count': data['count'], 'avg_revenue': round(avg_rev, 2)})
    result.sort(key=lambda x: x['avg_revenue'], reverse=True)
    return jsonify(result[:10])
