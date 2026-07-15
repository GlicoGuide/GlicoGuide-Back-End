from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.pontos import PontosEvento

pontos_bp = Blueprint('pontos', __name__)

# Tabela de pontos por evento
PONTOS_POR_EVENTO = {
    'glicemia': 10,
    'prato':    20,
    'meta':     50,
}


def creditar_pontos(user_id: int, evento: str) -> int:
    """
    Registra um evento de pontuação para o usuário.
    Retorna a quantidade de pontos creditados.
    """
    pontos = PONTOS_POR_EVENTO.get(evento, 0)
    if pontos <= 0:
        return 0

    registro = PontosEvento(user_id=user_id, evento=evento, pontos=pontos)
    db.session.add(registro)
    # Não faz commit aqui — quem chama é responsável pelo commit
    return pontos


@pontos_bp.route('', methods=['GET'])
@jwt_required()
def total_pontos():
    """Retorna o total de GlicoPoints do usuário logado."""
    user_id = int(get_jwt_identity())

    total = (
        db.session.query(db.func.sum(PontosEvento.pontos))
        .filter_by(user_id=user_id)
        .scalar()
    ) or 0

    historico = (
        PontosEvento.query
        .filter_by(user_id=user_id)
        .order_by(PontosEvento.created_at.desc())
        .limit(20)
        .all()
    )

    return jsonify({
        "total_pontos": total,
        "historico": [
            {
                "evento":     e.evento,
                "pontos":     e.pontos,
                "created_at": e.created_at.isoformat(),
            }
            for e in historico
        ],
    }), 200


@pontos_bp.route('/meta', methods=['POST'])
@jwt_required()
def registrar_meta_concluida():
    """Credita o evento 'meta' quando o usuário conclui uma meta no app."""
    user_id = int(get_jwt_identity())

    pontos_creditados = creditar_pontos(user_id, 'meta')
    db.session.commit()

    total = (
        db.session.query(db.func.sum(PontosEvento.pontos))
        .filter_by(user_id=user_id)
        .scalar()
    ) or 0

    return jsonify({
        "pontos_creditados": pontos_creditados,
        "total_pontos": total,
    }), 201
