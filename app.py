from dotenv import load_dotenv
load_dotenv()

from flask import Flask, jsonify
import os
from extensions import db
from flask_migrate import Migrate
from config import Config
from flask_jwt_extended import JWTManager
from blueprints.auth import auth_bp
from blueprints.meals import meals_bp
from blueprints.glycemia import glycemia_bp
from blueprints.insulin import insulin_bp
from blueprints.chat import chat_bp
from blueprints.pontos import pontos_bp
from blueprints.medico import medico_bp

app = Flask(__name__)

# Diretório de uploads
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

app.config.from_object(Config)
db.init_app(app)
Migrate(app, db)
JWTManager(app)

app.register_blueprint(auth_bp,     url_prefix='/api/auth')
app.register_blueprint(meals_bp,    url_prefix='/api/meals')
app.register_blueprint(glycemia_bp, url_prefix='/api/glycemia')
app.register_blueprint(insulin_bp,  url_prefix='/api/insulin')
app.register_blueprint(chat_bp,     url_prefix='/api/chat')
app.register_blueprint(pontos_bp,   url_prefix='/api/pontos')
app.register_blueprint(medico_bp,   url_prefix='/api/medico')

# Importa models para que o Flask-Migrate os detecte
from models.user import User       # noqa: F401
from models.meal import Meal       # noqa: F401
from models.glycemia import GlycemiaRecord  # noqa: F401
from models.pontos import PontosEvento      # noqa: F401
from models.vinculo_medico_paciente import VinculoMedicoPaciente  # noqa: F401


@app.route('/')
def home():
    return jsonify({
        "app": "GlicoGuide API",
        "version": "1.0.0",
        "docs": "/info"
    })


@app.route('/info')
def info():
    return jsonify({
        "app_name": "GlicoGuide - easy diabetes management",
        "version": "1.0.0",
        "description": "API para gerenciamento de diabetes com análise de refeições via IA.",
        "author": "GlicoGuide Research and Development Team",
        "contact": "@glicoguide"
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)
