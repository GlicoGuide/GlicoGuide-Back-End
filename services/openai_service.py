import base64
import os
from openai import OpenAI, AuthenticationError, APIConnectionError, RateLimitError
from openai.types.shared_params import ResponseFormatJSONObject
from openai.types.chat import ChatCompletionSystemMessageParam, ChatCompletionUserMessageParam
import json
from dotenv import load_dotenv

load_dotenv()


def get_client():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY não encontrada nas variáveis de ambiente.")
    return OpenAI(api_key=api_key)


def encode_image_to_base64(image_data):
    """Codifica os dados binários de uma imagem para Base64."""
    return base64.b64encode(image_data).decode('utf-8')


def check_openai_connection():
    """
    Verifica conectividade com a API da OpenAI.
    Retorna uma tupla (bool, str) indicando sucesso/erro e mensagem.
    """
    try:
        client = get_client()
        messages: list[ChatCompletionUserMessageParam] = [
            {"role": "user", "content": "Hello!"}
        ]
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=5
        )
        if response.choices:
            return True, "Conexão com OpenAI estabelecida com sucesso!"
        return False, "Erro inesperado ao verificar a conexão com OpenAI."
    except AuthenticationError:
        return False, "Erro de autenticação: Verifique sua chave API da OpenAI."
    except APIConnectionError:
        return False, "Erro de conexão: Não foi possível conectar aos servidores da OpenAI."
    except RateLimitError:
        return False, "Erro de limite de taxa: Sua cota de requisições OpenAI pode ter sido excedida."
    except Exception as e:
        return False, f"Erro inesperado: {str(e)}"


def analyze_meal_image(image_data, peso_prato_g=None, prompt_text=None):
    """
    Envia uma imagem para o GPT-4o identificar alimentos e estimar carboidratos.

    Args:
        image_data: Dados binários da imagem.
        peso_prato_g: Peso total do prato em gramas (opcional, melhora a estimativa).
        prompt_text: Prompt textual adicional (opcional).

    Returns:
        Dicionário com a análise da refeição, ou None em caso de erro.
    """
    raw_content: str = ""
    try:
        client = get_client()
        base64_image = encode_image_to_base64(image_data)

        # Detecta o tipo MIME pelos magic bytes
        if image_data[:8] == b'\x89PNG\r\n\x1a\n':
            mime_type = "image/png"
        else:
            mime_type = "image/jpeg"

        system_prompt = (
            "Você é um assistente especializado em nutrição e identificação de alimentos. "
            "Sua tarefa é analisar a imagem fornecida, identificar os componentes da refeição, "
            "estimar a porção em gramas e os carboidratos de cada item com base em tabelas nutricionais "
            "como TACO e USDA. Retorne sempre um JSON padronizado."
        )

        user_content: list = []

        if prompt_text:
            user_content.append({"type": "text", "text": prompt_text})

        # Instrução base com calibração pelo peso do prato, se fornecido
        peso_info = (
            f" O peso total do prato é de {peso_prato_g}g — use esse valor para calibrar "
            f"as estimativas de porção de cada item."
            if peso_prato_g else ""
        )

        user_content.append({"type": "text", "text": (
            f"Com base na imagem, identifique os principais itens alimentares e estime os carboidratos.{peso_info} "
            "Retorne a resposta EXCLUSIVAMENTE no seguinte formato JSON:\n"
            "{\n"
            "  \"refeicao_detectada\": \"Sim\" ou \"Não\",\n"
            "  \"componentes\": [\n"
            "    { \"nome\": \"Nome do alimento\", \"porcao_g\": 150, \"carboidratos_g\": 45 },\n"
            "    { \"nome\": \"Nome do alimento 2\", \"porcao_g\": 100, \"carboidratos_g\": 14 }\n"
            "  ],\n"
            "  \"total_carboidratos_g\": 59,\n"
            "  \"observacoes\": \"Observações gerais sobre a refeição.\"\n"
            "}"
        )})

        user_content.append({
            "type": "image_url",
            "image_url": {"url": f"data:{mime_type};base64,{base64_image}"},
        })

        messages: list[ChatCompletionSystemMessageParam | ChatCompletionUserMessageParam] = [
            ChatCompletionSystemMessageParam(role="system", content=system_prompt),
            ChatCompletionUserMessageParam(role="user", content=user_content),
        ]

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=800,
            response_format=ResponseFormatJSONObject(type="json_object")
        )

        raw_content = response.choices[0].message.content or ""
        return json.loads(raw_content)

    except json.JSONDecodeError as e:
        print(f"Erro ao decodificar JSON da OpenAI: {e}\nResposta bruta: {raw_content}")
        return None
    except Exception as e:
        print(f"Erro ao chamar a API da OpenAI: {e}")
        return None


def chat_with_ai(mensagem: str, historico: list, contexto_saude: str = "") -> str | None:
    """
    Envia uma mensagem ao Glico AI com histórico e contexto de saúde do usuário.

    Args:
        mensagem: Mensagem atual do usuário.
        historico: Lista de mensagens anteriores [{role, content}, ...].
        contexto_saude: Resumo das glicemias e refeições recentes do usuário.

    Returns:
        Resposta da IA como string, ou None em caso de erro.
    """
    try:
        client = get_client()

        system_prompt = (
            "Você é o Glico AI, assistente especializado em diabetes e nutrição do app GlicoGuide. "
            "Seu objetivo é ajudar pessoas com diabetes a gerenciar sua alimentação e glicemia de forma prática. "
            "Seja claro, empático e evite linguagem técnica desnecessária. "
            "Nunca substitua orientação médica profissional — sempre recomende consultar o médico para decisões clínicas importantes."
        )

        if contexto_saude:
            system_prompt += f"\n\nContexto de saúde atual do usuário:\n{contexto_saude}"

        messages: list = [{"role": "system", "content": system_prompt}]

        # Adiciona histórico (limita a 10 mensagens para não estourar o contexto)
        for msg in historico[-10:]:
            if msg.get("role") in ("user", "assistant") and msg.get("content"):
                messages.append({"role": msg["role"], "content": msg["content"]})

        messages.append({"role": "user", "content": mensagem})

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=500
        )

        if response.choices and response.choices[0].message.content:
            return response.choices[0].message.content
        return None

    except AuthenticationError:
        print("Erro de autenticação no chat com IA.")
        return None
    except APIConnectionError:
        print("Erro de conexão no chat com IA.")
        return None
    except RateLimitError:
        print("Limite de taxa excedido no chat com IA.")
        return None
    except Exception as e:
        print(f"Erro inesperado no chat com IA: {str(e)}")
        return None


def simple_chat_command(user_prompt: str) -> str | None:
    """Envia um prompt de texto simples para o GPT e retorna a resposta."""
    try:
        client = get_client()
        messages: list[ChatCompletionUserMessageParam] = [
            {"role": "user", "content": user_prompt}
        ]
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=100
        )
        if response.choices and response.choices[0].message.content:
            return response.choices[0].message.content
        return None
    except Exception as e:
        print(f"Erro ao tentar comando simples no ChatGPT: {str(e)}")
        return None
