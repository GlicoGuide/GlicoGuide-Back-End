from extensions import db
from datetime import datetime, timezone


class VinculoMedicoPaciente(db.Model):
    """
    Preparação de schema para a funcionalidade médico-paciente (ver spec.md,
    Tarefa 3). Ainda não tem nenhuma rota/tela usando esta tabela — existe só
    pra não exigir migration destrutiva quando a feature for implementada.

    Desenho previsto (não implementado ainda): médico gera um convite
    (invite_token), paciente aprova explicitamente (status vira 'aprovado').
    Nunca é automático — exige consentimento do paciente.
    """
    __tablename__ = 'vinculos_medico_paciente'

    id           = db.Column(db.Integer, primary_key=True)

    # unique=True garante 1 médico por paciente (paciente só aparece uma vez)
    paciente_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    medico_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # 'pendente' | 'aprovado' | 'revogado'
    status       = db.Column(db.String(20), nullable=False, default='pendente')

    invite_token = db.Column(db.String(64), unique=True, nullable=True)

    created_at   = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    approved_at  = db.Column(db.DateTime, nullable=True)

    paciente = db.relationship('User', foreign_keys=[paciente_id])
    medico   = db.relationship('User', foreign_keys=[medico_id])
