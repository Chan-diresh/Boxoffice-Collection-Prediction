from flask import Flask
from flask_cors import CORS
from database import db, init_db
from routes.predict import predict_bp
from routes.movies import movies_bp
from routes.sentiment import sentiment_bp
import os

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(BASE_DIR, 'boxoffice.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'boxoffice-secret-2024'

db.init_app(app)

app.register_blueprint(predict_bp, url_prefix='/api')
app.register_blueprint(movies_bp, url_prefix='/api')
app.register_blueprint(sentiment_bp, url_prefix='/api')

with app.app_context():
    init_db()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
