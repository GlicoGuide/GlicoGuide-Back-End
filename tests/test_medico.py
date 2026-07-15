def test_resumo_sem_dados(client, auth_headers):
    res = client.get('/api/medico/resumo', headers=auth_headers)
    data = res.get_json()

    assert res.status_code == 200
    assert data['glicemia']['total_medicoes'] == 0
    assert data['glicemia']['media_mgdl'] is None
    assert data['glicemia']['hba1c_estimada_pct'] is None


def test_resumo_calcula_media_e_hba1c(client, auth_headers):
    for valor in (90, 110):
        client.post('/api/glycemia', json={'valor_mgdl': valor}, headers=auth_headers)

    res = client.get('/api/medico/resumo', headers=auth_headers)
    data = res.get_json()['glicemia']

    assert data['total_medicoes'] == 2
    assert data['media_mgdl'] == 100.0
    # HbA1c(%) = (100 + 46.7) / 28.7 ≈ 5.1
    assert data['hba1c_estimada_pct'] == 5.1
    assert data['faixas']['normal'] == 2


def test_resumo_requires_auth(client):
    res = client.get('/api/medico/resumo')
    assert res.status_code == 401
