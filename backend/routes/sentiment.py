from flask import Blueprint, request, jsonify
from database import db, Movie
import re

sentiment_bp = Blueprint('sentiment', __name__)

# Simplified lexicon-based fallback (works without trained model files)
POSITIVE_WORDS = set([
    'amazing', 'excellent', 'fantastic', 'wonderful', 'brilliant', 'superb',
    'outstanding', 'incredible', 'magnificent', 'spectacular', 'awesome',
    'great', 'good', 'best', 'love', 'loved', 'perfect', 'beautiful',
    'masterpiece', 'thrilling', 'captivating', 'stunning', 'enjoyable',
    'entertaining', 'engaging', 'recommend', 'must-see', 'impressive',
    'hilarious', 'touching', 'emotional', 'powerful', 'riveting'
])

NEGATIVE_WORDS = set([
    'terrible', 'awful', 'horrible', 'dreadful', 'disappointing', 'boring',
    'waste', 'bad', 'worst', 'poor', 'mediocre', 'uninteresting', 'dull',
    'stupid', 'ridiculous', 'pointless', 'forgettable', 'lifeless', 'flat',
    'failure', 'mess', 'unwatchable', 'avoid', 'regret', 'rubbish',
    'pathetic', 'tedious', 'predictable', 'generic', 'lackluster'
])

def clean_text(text):
    text = re.sub(r'<.*?>', '', text)
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    return text.lower()

def analyze_sentiment(text):
    cleaned = clean_text(text)
    words = cleaned.split()
    pos = sum(1 for w in words if w in POSITIVE_WORDS)
    neg = sum(1 for w in words if w in NEGATIVE_WORDS)
    total = pos + neg if (pos + neg) > 0 else 1

    score = pos / total
    if score > 0.55:
        label = 'positive'
    elif score < 0.45:
        label = 'negative'
    else:
        label = 'neutral'

    confidence = abs(score - 0.5) * 2
    return {
        'label': label,
        'score': round(score, 4),
        'confidence': round(confidence, 4),
        'positive_words': pos,
        'negative_words': neg,
        'total_signal_words': pos + neg,
    }

@sentiment_bp.route('/sentiment', methods=['POST'])
def sentiment():
    data = request.get_json()
    if not data or 'review' not in data:
        return jsonify({'error': 'Missing review text'}), 400

    review = data['review']
    if len(review.strip()) < 10:
        return jsonify({'error': 'Review too short'}), 400

    result = analyze_sentiment(review)
    movie_id = data.get('movie_id')

    if movie_id:
        movie = Movie.query.get(movie_id)
        if movie:
            movie.sentiment_score = result['score']
            movie.sentiment_label = result['label']
            db.session.commit()

    return jsonify({'success': True, **result})

@sentiment_bp.route('/sentiment/batch', methods=['POST'])
def sentiment_batch():
    data = request.get_json()
    reviews = data.get('reviews', [])
    if not reviews:
        return jsonify({'error': 'No reviews provided'}), 400

    results = [analyze_sentiment(r) for r in reviews[:20]]
    pos = sum(1 for r in results if r['label'] == 'positive')
    neg = sum(1 for r in results if r['label'] == 'negative')
    neu = sum(1 for r in results if r['label'] == 'neutral')
    avg_score = sum(r['score'] for r in results) / len(results)

    return jsonify({
        'results': results,
        'summary': {
            'total': len(results),
            'positive': pos,
            'negative': neg,
            'neutral': neu,
            'avg_score': round(avg_score, 4),
            'overall_label': 'positive' if avg_score > 0.5 else 'negative',
        }
    })
