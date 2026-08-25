from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.meal import Meal, MealItem
from services.openai_service import analyze_meal_image
from services.insulin_service import (
    calcular_bolus,
    validar_parametros_clinicos,
    avaliar_confiabilidade,
    ParametroClinicoInvalido,
)
from blueprints.pontos import creditar_pontos

insulin_bp = Blueprint('insulin', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@insulin_bp.route('/calcular', methods=['POST'])
@jwt_required()
def calcular_insulina():
    if 'imagem' not in request.files:
        return jsonify({"message": "Nenhum arquivo 'imagem' enviado na requisição."}), 400

    file = request.files['imagem']

    if file.filename == '':
        return jsonify({"message": "Nenhum arquivo selecionado."}), 400

    if not allowed_file(file.filename):
        return jsonify({"message": "Tipo de arquivo não permitido. Apenas PNG, JPG e JPEG são aceitos."}), 400

    glicemia_atual_raw = request.form.get('glicemia_atual')
    if not glicemia_atual_raw:
        return jsonify({"message": "Campo 'glicemia_atual' é obrigatório."}), 400

    try:
        glicemia_atual = float(glicemia_atual_raw)
        if glicemia_atual <= 0:
            return jsonify({"message": "O valor de 'glicemia_atual' deve ser positivo."}), 400

        glicemia_alvo = float(request.form.get('glicemia_alvo', 100))
        ratio_carb = float(request.form.get('ratio_carb', 15))
        fator_correcao = float(request.form.get('fator_correcao', 40))

        peso_prato_raw = request.form.get('peso_prato_g')
        peso_prato_g = float(peso_prato_raw) if peso_prato_raw else None

    except ValueError:
        return jsonify({"message": "Parâmetros numéricos inválidos."}), 400

    try:
        validar_parametros_clinicos(ratio_carb, fator_correcao)
    except ParametroClinicoInvalido as e:
        return jsonify({"message": str(e)}), 400

    try:
        image_data = file.read()
        analysis = analyze_meal_image(image_data, peso_prato_g=peso_prato_g)

        if not analysis:
            return jsonify({"message": "Falha ao analisar a imagem com a OpenAI."}), 500

        total_carbs = analysis.get('total_carboidratos_g', 0)
        insulina = calcular_bolus(
            total_carboidratos_g=total_carbs,
            glicemia_atual=glicemia_atual,
            glicemia_alvo=glicemia_alvo,
            ratio_carb=ratio_carb,
            fator_correcao=fator_correcao
        )

        confiabilidade = avaliar_confiabilidade(total_carbs, insulina['bolus_total_u'])
        resultado_confiavel = not confiabilidade['confianca_baixa'] and not confiabilidade['requer_confirmacao']

        user_id = int(get_jwt_identity())
        meal = Meal(
            user_id=user_id,
            total_carboidratos_g=total_carbs,
            bolus_total_u=insulina['bolus_total_u'],
            glicemia_atual_mgdl=glicemia_atual,
            peso_prato_g=peso_prato_g
        )
        db.session.add(meal)
        db.session.flush()  # precisa do meal.id antes do commit pra linkar os MealItem

        for item in analysis.get('componentes', []):
            db.session.add(MealItem(
                meal_id=meal.id,
                nome=item['nome'],
                porcao_g=item['porcao_g'],
                carboidratos_g=item['carboidratos_g']
            ))

        # Refeições sinalizadas como pouco confiáveis não geram pontos: evita
        # premiar o usuário por um número que ele ainda precisa confirmar.
        if resultado_confiavel:
            creditar_pontos(user_id, 'prato')

        db.session.commit()

        return jsonify({
            "message": "Cálculo realizado com sucesso.",
            "meal_id": meal.id,
            "analise_refeicao": analysis,
            "calculo_insulina": insulina,
            "confianca_baixa": confiabilidade['confianca_baixa'],
            "requer_confirmacao": confiabilidade['requer_confirmacao'],
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": f"Erro interno do servidor: {str(e)}"}), 500
