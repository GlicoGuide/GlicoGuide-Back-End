import os

os.environ.setdefault('DATABASE_URL', 'sqlite:///:memory:')
os.environ.setdefault('JWT_SECRET_KEY', 'test-secret-key')

import pytest

from app import app as flask_app
from extensions import db as _db


@pytest.fixture()
def app():
    flask_app.config.update(TESTING=True)
    with flask_app.app_context():
        _db.create_all()
        yield flask_app
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def usuario_registrado(client):
    client.post('/api/auth/register', json={
        'name': 'Paciente Teste',
        'email': 'paciente@exemplo.com',
        'password': 'senha123',
        'consentimento': True,
    })
    return {'email': 'paciente@exemplo.com', 'password': 'senha123'}


@pytest.fixture()
def auth_headers(client, usuario_registrado):
    res = client.post('/api/auth/login', json=usuario_registrado)
    token = res.get_json()['token']
    return {'Authorization': f'Bearer {token}'}
