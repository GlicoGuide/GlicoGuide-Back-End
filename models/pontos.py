from extensions import db
from datetime import datetime, timezone


class PontosEvento(db.Model):
    __tablename__ = 'pontos_eventos'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    evento     = db.Column(db.String(50), nullable=False)   # ex: 'glicemia', 'prato', 'meta'
    pontos     = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
