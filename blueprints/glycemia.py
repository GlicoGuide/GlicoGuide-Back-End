from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.glycemia import GlycemiaRecord

glycemia_bp = Blueprint('glycemia', __name__)

@glycemia_bp.route('', methods=['POST'])
@jwt_required()
def registrar_glicemia():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'valor_mgdl'not in data:
        return jsonify({"error": "Campo 'valor_mgdl' é obrigatorio."}), 400

    registro = GlycemiaRecord(
        user_id=user_id,
        valor_mgdl=data['valor_mgdl']
    )
    db.session.add(registro)
    db.session.commit()

    return jsonify({"message": "Glicemia registrada com sucesso.", "id": registro.id}), 201


@glycemia_bp.route('', methods=['GET'])
@jwt_required()
def listar_glicemias():
    user_id = int(get_jwt_identity())
    registros = GlycemiaRecord.query.filter_by(user_id=user_id).order_by(GlycemiaRecord.created_at.desc()).all()

    resultado = []
    for r in registros:
        resultado.append({
            "id": r.id,
            "valor_mgdl": r.valor_mgdl,
            "created_at": r.created_at.isoformat()
        })

    return jsonify(resultado), 200
