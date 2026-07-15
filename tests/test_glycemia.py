import pytest
from blueprints.glycemia import classificar_glicemia


@pytest.mark.parametrize('valor,nivel_esperado', [
    (55, 'hipoglicemia'),
    (69, 'hipoglicemia'),
    (70, 'normal'),
    (99, 'normal'),
    (100, 'atencao'),
    (180, 'atencao'),
    (181, 'alta'),
    (250, 'alta'),
    (251, 'critica'),
    (400, 'critica'),
])
def test_classificar_glicemia_niveis(valor, nivel_esperado):
    assert classificar_glicemia(valor)['nivel'] == nivel_esperado


def test_registrar_glicemia_credita_pontos_e_retorna_alerta(client, auth_headers):
    res = client.post('/api/glycemia', json={'valor_mgdl': 55}, headers=auth_headers)
    data = res.get_json()

    assert res.status_code == 201
    assert data['alerta']['nivel'] == 'hipoglicemia'

    pontos_res = client.get('/api/pontos', headers=auth_headers)
    assert pontos_res.get_json()['total_pontos'] == 10


def test_registrar_glicemia_valor_invalido(client, auth_headers):
    res = client.post('/api/glycemia', json={'valor_mgdl': 'abc'}, headers=auth_headers)
    assert res.status_code == 400


def test_listar_glicemia_requires_auth(client):
    res = client.get('/api/glycemia')
    assert res.status_code == 401
