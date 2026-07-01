from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.glycemia import GlycemiaRecord
from models.meal import Meal
from services.openai_service import chat_with_ai

chat_bp = Blueprint('chat', __name__)


def _montar_contexto_saude(user_id: int) -> str:
    """
    Monta um resumo de saúde do usuário com base nos dados recentes do banco,
    para enriquecer o contexto enviado ao GPT-4o.
    """
    linhas = []

    # Últimas 5 glicemias
    glicemias = (
        GlycemiaRecord.query
        .filter_by(user_id=user_id)
        .order_by(GlycemiaRecord.created_at.desc())
        .limit(5)
        .all()
    )
    if glicemias:
        valores = [f"{g.valor_mgdl:.0f} mg/dL ({g.created_at.strftime('%d/%m %H:%M')})" for g in glicemias]
        linhas.append("Últimas glicemias: " + ", ".join(valores))

    # Últimas 3 refeições
    refeicoes = (
        Meal.query
        .filter_by(user_id=user_id)
        .order_by(Meal.created_at.desc())
        .limit(3)
        .all()
    )
    if refeicoes:
        resumos = [
            f"{r.total_carboidratos_g:.0f}g de carbo, {r.bolus_total_u:.1f}U de insulina ({r.created_at.strftime('%d/%m %H:%M')})"
            for r in refeicoes
        ]
        linhas.append("Últimas refeições: " + " | ".join(resumos))

    return "\n".join(linhas)


@chat_bp.route('/mensagem', methods=['POST'])
@jwt_required()
def enviar_mensagem():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or not data.get('mensagem', '').strip():
        return jsonify({"message": "Campo 'mensagem' é obrigatório."}), 400

    mensagem = data['mensagem'].strip()
    historico = data.get('historico', [])

    if not isinstance(historico, list):
        return jsonify({"message": "Campo 'historico' deve ser uma lista."}), 400

    try:
        contexto = _montar_contexto_saude(user_id)
        resposta = chat_with_ai(mensagem, historico, contexto_saude=contexto)

        if not resposta:
            return jsonify({"message": "Falha ao obter resposta da IA."}), 500

        return jsonify({"resposta": resposta}), 200

    except Exception as e:
        return jsonify({"message": f"Erro interno do servidor: {str(e)}"}), 500
