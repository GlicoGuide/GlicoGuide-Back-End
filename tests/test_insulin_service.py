import pytest

from services.insulin_service import (
    calcular_bolus,
    validar_parametros_clinicos,
    avaliar_confiabilidade,
    ParametroClinicoInvalido,
)


def test_calcular_bolus_combina_refeicao_e_correcao():
    resultado = calcular_bolus(
        total_carboidratos_g=60,
        glicemia_atual=200,
        glicemia_alvo=100,
        ratio_carb=15,
        fator_correcao=40,
    )
    assert resultado['bolus_refeicao_u'] == 4.0
    assert resultado['bolus_correcao_u'] == 2.5
    assert resultado['bolus_total_u'] == 6.5


def test_calcular_bolus_nunca_e_negativo():
    resultado = calcular_bolus(
        total_carboidratos_g=0,
        glicemia_atual=60,
        glicemia_alvo=100,
        ratio_carb=15,
        fator_correcao=40,
    )
    assert resultado['bolus_total_u'] == 0


def test_validar_parametros_clinicos_aceita_faixa_plausivel():
    validar_parametros_clinicos(ratio_carb=15, fator_correcao=40)  # não deve levantar


@pytest.mark.parametrize('ratio_carb', [0, 1, 4.9, 25.1, 999])
def test_validar_parametros_clinicos_rejeita_ratio_carb_fora_da_faixa(ratio_carb):
    with pytest.raises(ParametroClinicoInvalido):
        validar_parametros_clinicos(ratio_carb=ratio_carb, fator_correcao=40)


@pytest.mark.parametrize('fator_correcao', [0, 5, 14.9, 100.1, 500])
def test_validar_parametros_clinicos_rejeita_fator_correcao_fora_da_faixa(fator_correcao):
    with pytest.raises(ParametroClinicoInvalido):
        validar_parametros_clinicos(ratio_carb=15, fator_correcao=fator_correcao)


def test_avaliar_confiabilidade_ok_dentro_das_faixas():
    resultado = avaliar_confiabilidade(total_carboidratos_g=60, bolus_total_u=6.5)
    assert resultado == {'confianca_baixa': False, 'requer_confirmacao': False}


def test_avaliar_confiabilidade_sinaliza_carboidrato_implausivel():
    resultado = avaliar_confiabilidade(total_carboidratos_g=5000, bolus_total_u=6.5)
    assert resultado['confianca_baixa'] is True


def test_avaliar_confiabilidade_sinaliza_dose_acima_do_teto():
    resultado = avaliar_confiabilidade(total_carboidratos_g=60, bolus_total_u=20)
    assert resultado['requer_confirmacao'] is True
