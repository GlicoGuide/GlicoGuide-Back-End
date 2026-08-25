from extensions import db
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash


class User(db.Model):
    __tablename__ = 'users'

    id                   = db.Column(db.Integer, primary_key=True)
    name                 = db.Column(db.String(100), nullable=False)
    email                = db.Column(db.String(150), unique=True, nullable=False)
    password             = db.Column(db.String(255), nullable=False)

    # LGPD — quando o usuário aceitou enviar dados de saúde pra análise (fotos, chat etc)

    consentimento_dados  = db.Column(db.Boolean, nullable=False, default=False)
    consentimento_data   = db.Column(db.DateTime, nullable=True)

    # controle de tentativas de login, ver blueprints/auth.py

    login_falhas         = db.Column(db.Integer, nullable=False, default=0)
    login_bloqueado_ate  = db.Column(db.DateTime, nullable=True)

    created_at           = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Preparação para a funcionalidade médico-paciente (ver spec.md, Tarefa 3).
    # Ainda sem rota/tela usando isso — só schema, pra não exigir migration
    # destrutiva quando a feature for implementada de verdade. Valores
    # esperados a nível de aplicação: 'paciente' | 'medico'.
    tipo_usuario         = db.Column(db.String(20), nullable=False, server_default='paciente')

    def set_password(self, password: str) -> None:
        self.password = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password, password)
