from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.glycemia import GlycemiaRecord
from blueprints.pontos import creditar_pontos

glycemia_bp = Blueprint('glycemia', __name__)


def classificar_glicemia(valor: float) -> dict:
    """Classifica o valor de glicemia e retorna o alerta clínico."""
    if valor < 70:
        return {
            "nivel": "hipoglicemia",
            "mensagem": f"Glicemia muito baixa ({valor:.0f} mg/dL). Tome uma ação imediata."
        }
    elif valor <= 99:
        return {
            "nivel": "normal",
            "mensagem": f"Glicemia normal em jejum ({valor:.0f} mg/dL)."
        }
    elif valor <= 180:
        return {
            "nivel": "atencao",
            "mensagem": f"Glicemia aceitável pós-refeição ({valor:.0f} mg/dL)."
        }
    elif valor <= 250:
        return {
            "nivel": "alta",
            "mensagem": f"Hiperglicemia moderada ({valor:.0f} mg/dL). Monitore com atenção."
        }
    else:
        return {
            "nivel": "critica",
            "mensagem": f"Glicemia muito alta ({valor:.0f} mg/dL). Verifique com seu médico."
        }


@glycemia_bp.route('', methods=['POST'])
@jwt_required()
def registrar_glicemia():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'valor_mgdl' not in data:
        return jsonify({"message": "Campo 'valor_mgdl' é obrigatório."}), 400

    try:
        valor = float(data['valor_mgdl'])
        if valor <= 0:
            return jsonify({"message": "O valor de 'valor_mgdl' deve ser positivo."}), 400
    except (TypeError, ValueError):
        return jsonify({"message": "O valor de 'valor_mgdl' deve ser numérico."}), 400

    registro = GlycemiaRecord(user_id=user_id, valor_mgdl=valor)
    db.session.add(registro)
    creditar_pontos(user_id, 'glicemia')
    db.session.commit()

    alerta = classificar_glicemia(valor)

    return jsonify({
        "id": registro.id,
        "valor_mgdl": registro.valor_mgdl,
        "created_at": registro.created_at.isoformat(),
        "alerta": alerta
    }), 201


@glycemia_bp.route('', methods=['GET'])
@jwt_required()
def listar_glicemias():
    user_id = int(get_jwt_identity())
    registros = GlycemiaRecord.query.filter_by(user_id=user_id).order_by(
        GlycemiaRecord.created_at.desc()
    ).all()

    resultado = [
        {
            "id": r.id,
            "valor_mgdl": r.valor_mgdl,
            "created_at": r.created_at.isoformat(),
            "alerta": classificar_glicemia(r.valor_mgdl)
        }
        for r in registros
    ]

    return jsonify(resultado), 200
