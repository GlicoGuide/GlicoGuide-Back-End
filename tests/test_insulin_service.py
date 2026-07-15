from services.insulin_service import calcular_bolus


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
