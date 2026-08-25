# Faixas de referência clínica (ADA/ISPAD e configurações padrão de dispositivos
# comerciais de insulina — ver spec.md, seção "Redundância anti-alucinação").
# Não são prescrição: servem só para bloquear valores claramente fora de qualquer
# uso clínico real, enquanto o sistema não tem um perfil clínico por paciente
# configurado por um profissional de saúde.
RATIO_CARB_MIN = 5
RATIO_CARB_MAX = 25
FATOR_CORRECAO_MIN = 15
FATOR_CORRECAO_MAX = 100
CARBOIDRATOS_MAX_G = 250
BOLUS_TETO_U = 15


class ParametroClinicoInvalido(ValueError):
    """ratio_carb ou fator_correcao fora da faixa clínica plausível."""


def validar_parametros_clinicos(ratio_carb: float, fator_correcao: float) -> None:
    """
    Rejeita parâmetros clínicos fora de qualquer faixa de uso real, antes de
    calcular qualquer dose com eles. Levanta ParametroClinicoInvalido se inválido.
    """
    if not (RATIO_CARB_MIN <= ratio_carb <= RATIO_CARB_MAX):
        raise ParametroClinicoInvalido(
            f"ratio_carb deve estar entre {RATIO_CARB_MIN} e {RATIO_CARB_MAX} "
            "gramas de carboidrato por unidade de insulina."
        )
    if not (FATOR_CORRECAO_MIN <= fator_correcao <= FATOR_CORRECAO_MAX):
        raise ParametroClinicoInvalido(
            f"fator_correcao deve estar entre {FATOR_CORRECAO_MIN} e {FATOR_CORRECAO_MAX} "
            "mg/dL reduzidos por unidade de insulina."
        )


def avaliar_confiabilidade(total_carboidratos_g: float, bolus_total_u: float) -> dict:
    """
    Sinaliza quando a estimativa de carboidratos da IA ou a dose final calculada
    saem de faixas plausíveis, para o chamador exigir confirmação manual do
    usuário em vez de tratar o resultado como confiável por padrão. Nunca bloqueia
    sozinho — quem decide o que fazer com a flag é a camada de cima (rota/UI).
    """
    return {
        "confianca_baixa": total_carboidratos_g > CARBOIDRATOS_MAX_G,
        "requer_confirmacao": bolus_total_u > BOLUS_TETO_U,
    }


def calcular_bolus(
    total_carboidratos_g: float,
    glicemia_atual: float,
    glicemia_alvo: float,
    ratio_carb: float,
    fator_correcao: float,
) -> dict:
    """
    Calcula a dose de insulina bolus com base nos carboidratos da refeição
    e na glicemia atual do paciente.

    Args:
        total_carboidratos_g: Total de carboidratos da refeição em gramas.
        glicemia_atual:       Glicemia atual do paciente em mg/dL.
        glicemia_alvo:        Glicemia alvo em mg/dL.
        ratio_carb:           Gramas de carboidrato cobertos por 1 unidade de insulina.
        fator_correcao:       Quantos mg/dL 1 unidade de insulina reduz a glicemia.

    Returns:
        Dicionário com os componentes do cálculo e o bolus total recomendado.
    """
    bolus_refeicao = total_carboidratos_g / ratio_carb
    bolus_correcao = (glicemia_atual - glicemia_alvo) / fator_correcao
    bolus_total    = max(bolus_refeicao + bolus_correcao, 0)  # nunca negativo

    return {
        "bolus_refeicao_u": round(bolus_refeicao, 2),
        "bolus_correcao_u": round(bolus_correcao, 2),
        "bolus_total_u":    round(bolus_total, 2),
        "detalhes": {
            "total_carboidratos_g": total_carboidratos_g,
            "glicemia_atual_mgdl":  glicemia_atual,
            "glicemia_alvo_mgdl":   glicemia_alvo,
            "ratio_carb":           ratio_carb,
            "fator_correcao":       fator_correcao,
        },
    }
