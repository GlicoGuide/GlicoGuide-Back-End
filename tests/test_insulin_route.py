import io
from unittest.mock import patch

ANALISE_OK = {
    "refeicao_detectada": "Sim",
    "componentes": [
        {"nome": "Arroz", "porcao_g": 150, "carboidratos_g": 45},
        {"nome": "Feijão", "porcao_g": 100, "carboidratos_g": 15},
    ],
    "total_carboidratos_g": 60,
    "observacoes": "Refeição balanceada.",
}


def _post_calcular(client, auth_headers, **form_overrides):
    form = {
        'imagem': (io.BytesIO(b'fake-image-bytes'), 'prato.jpg'),
        'glicemia_atual': '150',
        'glicemia_alvo': '100',
        'ratio_carb': '15',
        'fator_correcao': '40',
    }
    form.update(form_overrides)
    return client.post(
        '/api/insulin/calcular',
        data=form,
        headers=auth_headers,
        content_type='multipart/form-data',
    )


@patch('blueprints.insulin.analyze_meal_image', return_value=ANALISE_OK)
def test_calcular_insulina_faixa_normal_credita_pontos_e_nao_sinaliza_nada(mock_analyze, client, auth_headers):
    res = _post_calcular(client, auth_headers)

    assert res.status_code == 200
    body = res.get_json()
    assert body['confianca_baixa'] is False
    assert body['requer_confirmacao'] is False
    assert body['calculo_insulina']['bolus_total_u'] > 0


@patch('blueprints.insulin.analyze_meal_image')
def test_calcular_insulina_carboidrato_implausivel_sinaliza_confianca_baixa(mock_analyze, client, auth_headers):
    mock_analyze.return_value = {**ANALISE_OK, 'total_carboidratos_g': 5000}

    res = _post_calcular(client, auth_headers)

    assert res.status_code == 200
    body = res.get_json()
    assert body['confianca_baixa'] is True


@patch('blueprints.insulin.analyze_meal_image', return_value=ANALISE_OK)
def test_calcular_insulina_dose_acima_do_teto_exige_confirmacao(mock_analyze, client, auth_headers):
    # glicemia bem acima do alvo empurra o bolus de correção pra cima do teto (15U)
    res = _post_calcular(client, auth_headers, glicemia_atual='900', fator_correcao='15')

    assert res.status_code == 200
    body = res.get_json()
    assert body['requer_confirmacao'] is True


def test_calcular_insulina_rejeita_ratio_carb_fora_da_faixa_clinica(client, auth_headers):
    res = _post_calcular(client, auth_headers, ratio_carb='999')

    assert res.status_code == 400


def test_calcular_insulina_rejeita_fator_correcao_fora_da_faixa_clinica(client, auth_headers):
    res = _post_calcular(client, auth_headers, fator_correcao='0.1')

    assert res.status_code == 400


def test_calcular_insulina_requires_auth(client):
    res = _post_calcular(client, auth_headers={})

    assert res.status_code == 401
