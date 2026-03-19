from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models.meal import Meal, MealItem

meals_bp = Blueprint('meals', __name__)


@meals_bp.route('', methods=['POST'])
@jwt_required()
def criar_refeicao():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data or 'total_carboidratos_g' not in data or 'bolus_total_u' not in data:
        return jsonify({"error": "total_carboidratos_g e bolus_total_u são obrigatórios."}), 400

    meal = Meal(
        user_id=user_id,
        total_carboidratos_g=data['total_carboidratos_g'],
        bolus_total_u=data['bolus_total_u'],
        observation=data.get('observation')
    )
    db.session.add(meal)
    db.session.flush()  # gera o meal.id sem commitar ainda

    for item in data.get('componentes', []):
        meal_item = MealItem(
            meal_id=meal.id,
            nome=item['nome'],
            porcao_g=item['porcao_g'],
            carboidratos_g=item['carboidratos_g']
        )
        db.session.add(meal_item)

    db.session.commit()
    return jsonify({"message": "Refeição salva com sucesso.", "meal_id": meal.id}), 201


@meals_bp.route('', methods=['GET'])
@jwt_required()
def listar_refeicoes():
    user_id = int(get_jwt_identity())
    meals = Meal.query.filter_by(user_id=user_id).order_by(Meal.created_at.desc()).all()

    resultado = []
    for meal in meals:
        resultado.append({
            "id": meal.id,
            "total_carboidratos_g": meal.total_carboidratos_g,
            "bolus_total_u": meal.bolus_total_u,
            "observation": meal.observation,
            "created_at": meal.created_at.isoformat(),
            "componentes": [
                {
                    "nome": item.nome,
                    "porcao_g": item.porcao_g,
                    "carboidratos_g": item.carboidratos_g
                } for item in meal.items
            ]
        })

    return jsonify(resultado), 200
