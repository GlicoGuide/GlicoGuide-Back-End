def test_creditar_pontos_meta(client, auth_headers):
    res = client.post('/api/pontos/meta', headers=auth_headers)
    data = res.get_json()

    assert res.status_code == 201
    assert data['pontos_creditados'] == 50
    assert data['total_pontos'] == 50


def test_pontos_meta_acumula_historico(client, auth_headers):
    client.post('/api/pontos/meta', headers=auth_headers)
    client.post('/api/pontos/meta', headers=auth_headers)

    res = client.get('/api/pontos', headers=auth_headers)
    data = res.get_json()

    assert data['total_pontos'] == 100
    assert len(data['historico']) == 2


def test_pontos_meta_requires_auth(client):
    res = client.post('/api/pontos/meta')
    assert res.status_code == 401
