from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.glycemia import GlycemiaRecord
from models.meal import Meal

medico_bp = Blueprint('medico', __name__)


@medico_bp.route('/resumo', methods=['GET'])
@jwt_required()
def resumo():
    """Estatísticas clínicas do usuário logado, para acompanhamento médico."""
    user_id = int(get_jwt_identity())

    glicemias = GlycemiaRecord.query.filter_by(user_id=user_id).all()
    meals = Meal.query.filter_by(user_id=user_id).all()

    # os "if total_glicemias" abaixo são só pra não dividir por zero
    # quando o paciente ainda não registrou nenhuma medição

    total_glicemias = len(glicemias)
    media = round(sum(g.valor_mgdl for g in glicemias) / total_glicemias, 1) if total_glicemias else None
    hipo = sum(1 for g in glicemias if g.valor_mgdl < 70)
    normal = sum(1 for g in glicemias if 70 <= g.valor_mgdl <= 180)
    alta = sum(1 for g in glicemias if g.valor_mgdl > 180)
    tempo_no_alvo = round((normal / total_glicemias) * 100, 1) if total_glicemias else None

    # fórmula ADAG (Nathan et al., Diabetes Care 2008) pra estimar HbA1c
    # a partir da glicemia média — é aproximação, não substitui exame de sangue

    hba1c_estimada = round((media + 46.7) / 28.7, 1) if media is not None else None

    total_meals = len(meals)
    total_carbs = sum(m.total_carboidratos_g for m in meals)
    media_carbs = round(total_carbs / total_meals, 1) if total_meals else None

    return jsonify({
        "glicemia": {
            "total_medicoes": total_glicemias,
            "media_mgdl": media,
            "tempo_no_alvo_pct": tempo_no_alvo,
            "hba1c_estimada_pct": hba1c_estimada,
            "faixas": {"hipoglicemia": hipo, "normal": normal, "alta": alta},
        },
        "refeicoes": {
            "total": total_meals,
            "total_carboidratos_g": round(total_carbs, 1),
            "media_carboidratos_g": media_carbs,
        },
    }), 200
