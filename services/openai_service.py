import base64 # services/openai_service.py
import os # Importa o módulo os para manipulação de arquivos e diretórios
from openai import OpenAI, AuthenticationError, APIConnectionError, RateLimitError
import json # Importa o módulo json
from dotenv import load_dotenv  # Importa a função para carregar variáveis de ambiente

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def encode_image_to_base64(image_data):
    """
    Codifica os dados binários de uma imagem para uma string Base64.
    """
    return base64.b64encode(image_data).decode('utf-8')

def check_openai_connection():
    """
    Tenta fazer uma chamada simples à API da OpenAI para verificar a conectividade.
    Retorna uma tupla (bool, str) indicando sucesso/erro e uma mensagem.
    """
    try:
        # Tenta uma chamada simples, como listar modelos, que não consome tokens significativos.
        # Ou uma chamada muito barata e rápida para um modelo de chat.
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", # Usando um modelo mais barato e rápido para o teste
            messages=[
                {"role": "user", "content": "Hello!"}
            ],
            max_tokens=5 # Apenas uma resposta mínima
        )
        # Se a resposta for bem-sucedida, a conexão está ok.
        if response.choices:
            return True, "Conexão com OpenAI estabelecida com sucesso!"
        return False, "Erro inesperado ao verificar a conexão com OpenAI."

    except AuthenticationError:
        return False, "Erro de autenticação: Verifique sua chave API da OpenAI."
    except APIConnectionError:
        return False, "Erro de conexão: Não foi possível conectar aos servidores da OpenAI. Verifique sua rede."
    except RateLimitError:
        return False, "Erro de limite de taxa: Sua cota de requisições OpenAI pode ter sido excedido."
    except Exception as e:
        return False, f"Erro inesperado ao verificar a conexão com OpenAI: {str(e)}"


def analyze_meal_image(image_data, prompt_text=None): # prompt_text agora é opcional
    """
    Envia uma imagem e um prompt para a API do OpenAI (GPT-4o ou similar)
    para identificar componentes de refeição, solicitando uma resposta JSON padronizada.

    Args:
        image_data: Os dados binários da imagem.
        prompt_text: (Opcional) Um prompt textual adicional.

    Returns:
        Um dicionário Python (parsed do JSON) contendo a análise, ou None em caso de erro.
    """
    try:
        base64_image = encode_image_to_base64(image_data)

        # Prompt detalhado para garantir um formato de saída JSON fixo
        system_prompt = (
            "Você é um assistente especializado em nutrição e identificação de alimentos. "
            "Sua tarefa é analisar a imagem fornecida, identificar os componentes da refeição "
            "e retornar essas informações em um formato JSON padronizado. "
            "Sempre inclua os campos 'refeicao_detectada', 'componentes' (uma lista de strings), "
            "e 'observacoes' (uma string com detalhes adicionais)."
        )

        user_content = []
        if prompt_text:
            user_content.append({"type": "text", "text": prompt_text})
        
        # Adiciona a instrução de saída JSON ao prompt do usuário
        user_content.append({"type": "text", "text": (
            "Com base na imagem, identifique os principais itens alimentares. "
            "Retorne a resposta EXCLUSIVAMENTE no seguinte formato JSON:\n"
            "{\n"
            "  \"refeicao_detectada\": \"Sim\" ou \"Não\",\n"
            "  \"componentes\": [\n"
            "    \"Item 1\",\n"
            "    \"Item 2\",\n"
            "    \"Item N\"\n"
            "  ],\n"
            "  \"observacoes\": \"Aqui você pode adicionar observações gerais sobre a refeição, como tipo de preparo, se parece saudável, etc.\"\n"
            "}"
        )})
        user_content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{base64_image}" # Assumindo JPEG, ajuste se necessário
            },
        })

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            max_tokens=500, # Aumentado um pouco para acomodar o JSON detalhado
            response_format={"type": "json_object"} # **Isto é crucial!**
        )
        
        # O modelo deve retornar um JSON válido, então tentamos parseá-lo
        json_response = json.loads(response.choices[0].message.content)
        return json_response
    except json.JSONDecodeError as e:
        print(f"Erro ao decodificar JSON da resposta da OpenAI: {e}")
        print(f"Resposta bruta: {response.choices[0].message.content}")
        return None
    except Exception as e:
        print(f"Erro ao chamar a API da OpenAI: {e}")
        return None

def simple_chat_command(user_prompt: str) -> str | None:
    """
    Envia um prompt de texto simples para o ChatGPT e retorna a resposta.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", # Usando um modelo rápido e mais barato para testes simples
            messages=[
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=100 # Limita o tamanho da resposta
        )
        if response.choices and response.choices[0].message.content:
            return response.choices[0].message.content
        return None
    except AuthenticationError:
        print("Erro de autenticação ao tentar comando simples no ChatGPT. Verifique sua chave API.")
        return None
    except APIConnectionError:
        print("Erro de conexão ao tentar comando simples no ChatGPT. Verifique sua rede.")
        return None
    except RateLimitError:
        print("Erro de limite de taxa ao tentar comando simples no ChatGPT. Sua conta pode ter sido excedida.")
        return None
    except Exception as e:
        print(f"Erro inesperado ao tentar comando simples no ChatGPT: {str(e)}")
        return None
