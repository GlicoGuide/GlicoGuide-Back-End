import re
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token, jwt_required, get_jwt_identity,
)
from datetime import datetime, timezone, timedelta
from models.user import User
from models.meal import Meal, MealItem
from models.glycemia import GlycemiaRecord
from models.pontos import PontosEvento
from extensions import db

auth_bp = Blueprint('auth', __name__)

EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')

MAX_TENTATIVAS_LOGIN = 5
BLOQUEIO_LOGIN_MINUTOS = 15


def _agora():
    """Horário atual em UTC, naive — compatível com as colunas DateTime do banco."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    if not data or not data.get('name') or not data.get('email') or not data.get('password'):
        return jsonify({"message": "Nome, email e senha são obrigatórios."}), 400

    if not EMAIL_RE.match(data['email']):
        return jsonify({"message": "Informe um email válido."}), 400

    if not data.get('consentimento'):
        return jsonify({"message": "É necessário aceitar a Política de Privacidade e os Termos de Uso para criar a conta."}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({"message": "Email já cadastrado."}), 409

    user = User(
        name=data['name'],
        email=data['email'],
        consentimento_dados=True,
        consentimento_data=datetime.now(timezone.utc),
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "Usuário criado com sucesso."}), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not data.get('email') or not data.get('password'):
        return jsonify({"message": "Email e senha são obrigatórios."}), 400

    user = User.query.filter_by(email=data['email']).first()

    # bloqueio ainda ativo? nem tenta validar a senha, já corta aqui

    if user and user.login_bloqueado_ate and user.login_bloqueado_ate > _agora():
        restante_min = int((user.login_bloqueado_ate - _agora()).total_seconds() // 60) + 1
        return jsonify({
            "message": f"Muitas tentativas de login. Tente novamente em {restante_min} min."
        }), 429

    if not user or not user.check_password(data['password']):
        # só conta tentativa se o email existe — não queremos vazar via
        # timing/lockout se um email está cadastrado ou não

        if user:
            user.login_falhas = (user.login_falhas or 0) + 1
            if user.login_falhas >= MAX_TENTATIVAS_LOGIN:
                user.login_bloqueado_ate = _agora() + timedelta(minutes=BLOQUEIO_LOGIN_MINUTOS)
            db.session.commit()

        return jsonify({"message": "Email ou senha inválidos."}), 401

    # login certo, zera o contador

    user.login_falhas = 0
    user.login_bloqueado_ate = None
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify({
        "token": token,
        "refresh_token": refresh_token,
        "name": user.name,
        "email": user.email,
    }), 200


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    user_id = get_jwt_identity()
    novo_token = create_access_token(identity=str(user_id))
    return jsonify({"token": novo_token}), 200


@auth_bp.route('/exportar-dados', methods=['GET'])
@jwt_required()
def exportar_dados():
    """Exporta todos os dados pessoais do usuário logado (portabilidade, LGPD art. 18)."""
    user_id = int(get_jwt_identity())
    user = db.get_or_404(User, user_id)

    glicemias = GlycemiaRecord.query.filter_by(user_id=user_id).order_by(GlycemiaRecord.created_at).all()
    meals = Meal.query.filter_by(user_id=user_id).order_by(Meal.created_at).all()
    pontos = PontosEvento.query.filter_by(user_id=user_id).order_by(PontosEvento.created_at).all()

    return jsonify({
        "usuario": {
            "name": user.name,
            "email": user.email,
            "consentimento_dados": user.consentimento_dados,
            "consentimento_data": user.consentimento_data.isoformat() if user.consentimento_data else None,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        },
        "glicemia": [
            {"valor_mgdl": g.valor_mgdl, "created_at": g.created_at.isoformat()}
            for g in glicemias
        ],
        "refeicoes": [
            {
                "total_carboidratos_g": m.total_carboidratos_g,
                "bolus_total_u": m.bolus_total_u,
                "glicemia_atual_mgdl": m.glicemia_atual_mgdl,
                "peso_prato_g": m.peso_prato_g,
                "observation": m.observation,
                "created_at": m.created_at.isoformat(),
                "componentes": [
                    {"nome": i.nome, "porcao_g": i.porcao_g, "carboidratos_g": i.carboidratos_g}
                    for i in m.items
                ],
            }
            for m in meals
        ],
        "pontos": [
            {"evento": p.evento, "pontos": p.pontos, "created_at": p.created_at.isoformat()}
            for p in pontos
        ],
    }), 200


@auth_bp.route('/conta', methods=['DELETE'])
@jwt_required()
def excluir_conta():
    """Exclui permanentemente a conta e todos os dados do usuário logado (LGPD art. 18)."""
    user_id = int(get_jwt_identity())
    user = db.get_or_404(User, user_id)

    meal_ids = [m.id for m in Meal.query.filter_by(user_id=user_id).all()]
    if meal_ids:
        MealItem.query.filter(MealItem.meal_id.in_(meal_ids)).delete(synchronize_session=False)
    Meal.query.filter_by(user_id=user_id).delete(synchronize_session=False)
    GlycemiaRecord.query.filter_by(user_id=user_id).delete(synchronize_session=False)
    PontosEvento.query.filter_by(user_id=user_id).delete(synchronize_session=False)
    db.session.delete(user)
    db.session.commit()

    return jsonify({"message": "Conta e dados excluídos com sucesso."}), 200
