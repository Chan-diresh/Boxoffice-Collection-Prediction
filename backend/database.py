from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Movie(db.Model):
    __tablename__ = 'movies'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    budget = db.Column(db.Float, nullable=False)
    genres = db.Column(db.String(200))
    runtime = db.Column(db.Float)
    original_language = db.Column(db.String(10), default='en')
    release_year = db.Column(db.Integer)
    popularity = db.Column(db.Float, default=5.0)
    has_collection = db.Column(db.Boolean, default=False)
    num_production_companies = db.Column(db.Integer, default=1)
    predicted_revenue = db.Column(db.Float)
    actual_revenue = db.Column(db.Float)
    sentiment_score = db.Column(db.Float)
    sentiment_label = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'budget': self.budget,
            'genres': self.genres,
            'runtime': self.runtime,
            'original_language': self.original_language,
            'release_year': self.release_year,
            'popularity': self.popularity,
            'has_collection': self.has_collection,
            'num_production_companies': self.num_production_companies,
            'predicted_revenue': self.predicted_revenue,
            'actual_revenue': self.actual_revenue,
            'sentiment_score': self.sentiment_score,
            'sentiment_label': self.sentiment_label,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }

class PredictionLog(db.Model):
    __tablename__ = 'prediction_logs'
    id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'))
    model_used = db.Column(db.String(50))
    predicted_revenue = db.Column(db.Float)
    roi = db.Column(db.Float)
    confidence = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'movie_id': self.movie_id,
            'model_used': self.model_used,
            'predicted_revenue': self.predicted_revenue,
            'roi': self.roi,
            'confidence': self.confidence,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
        }

def init_db():
    db.create_all()
    # Seed with sample data from the dataset if table is empty
    if Movie.query.count() == 0:
        sample_movies = [
            Movie(title="Avengers: Endgame", budget=400000000, genres="Action,Adventure,Sci-Fi",
                  runtime=181, original_language="en", release_year=2019, popularity=35.2,
                  has_collection=True, num_production_companies=3,
                  predicted_revenue=2750000000, actual_revenue=2797800564,
                  sentiment_label="positive", sentiment_score=0.92),
            Movie(title="Pirates of the Caribbean: On Stranger Tides", budget=379000000,
                  genres="Action,Adventure,Fantasy", runtime=136, original_language="en",
                  release_year=2011, popularity=20.5, has_collection=True, num_production_companies=2,
                  predicted_revenue=1020000000, actual_revenue=1045713802,
                  sentiment_label="positive", sentiment_score=0.74),
            Movie(title="Whiplash", budget=3300000, genres="Drama,Music", runtime=105,
                  original_language="en", release_year=2014, popularity=64.3,
                  has_collection=False, num_production_companies=3,
                  predicted_revenue=50000000, actual_revenue=49000000,
                  sentiment_label="positive", sentiment_score=0.89),
            Movie(title="Kahaani", budget=1200000, genres="Thriller,Drama", runtime=122,
                  original_language="hi", release_year=2012, popularity=3.2,
                  has_collection=False, num_production_companies=1,
                  predicted_revenue=12000000, actual_revenue=11000000,
                  sentiment_label="positive", sentiment_score=0.81),
            Movie(title="The Dark Knight", budget=185000000, genres="Action,Crime,Drama",
                  runtime=152, original_language="en", release_year=2008, popularity=28.4,
                  has_collection=True, num_production_companies=2,
                  predicted_revenue=1000000000, actual_revenue=1004558444,
                  sentiment_label="positive", sentiment_score=0.95),
            Movie(title="Joker", budget=55000000, genres="Crime,Drama,Thriller",
                  runtime=122, original_language="en", release_year=2019, popularity=18.6,
                  has_collection=False, num_production_companies=4,
                  predicted_revenue=990000000, actual_revenue=1074251311,
                  sentiment_label="positive", sentiment_score=0.77),
        ]
        db.session.bulk_save_objects(sample_movies)
        db.session.commit()
