# GlicoGuide API — Documentação

Base URL: `http://localhost:5001`

---

## Autenticação

As rotas protegidas requerem o token JWT no header:
```
Authorization: Bearer <token>
```

---

## Rotas Públicas

### GET /
Retorna mensagem de boas-vindas.

**Resposta 200**
```json
{
  "message": "Bem-vindo ao servidor Flask! Acesse /info para mais detalhes."
}
```

---

### GET /info
Retorna informações sobre o aplicativo.

**Resposta 200**
```json
{
  "app_name": "GlicoGuide - easy diabetes management",
  "version": "1.0.0",
  "description": "GlicoGuide é um aplicativo para facilitar o gerenciamento de diabetes.",
  "author": "GlicoGuide Research and Development Team",
  "contact": "@glicoguide"
}
```

---

### POST /api/auth/register
Cria um novo usuário.

**Body (JSON)**
```json
{
  "name": "João Silva",
  "email": "joao@email.com",
  "password": "123456"
}
```

**Resposta 201**
```json
{
  "message": "Usuário criado com sucesso."
}
```

**Erros**
| Código | Motivo |
|--------|--------|
| 400 | Nome, email ou senha ausentes |
| 409 | Email já cadastrado |

---

### POST /api/auth/login
Autentica o usuário e retorna um token JWT.

**Body (JSON)**
```json
{
  "email": "joao@email.com",
  "password": "123456"
}
```

**Resposta 200**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Erros**
| Código | Motivo |
|--------|--------|
| 400 | Email ou senha ausentes |
| 401 | Email ou senha inválidos |

---

## Rotas Protegidas

### POST /api/insulin/calcular
Analisa a foto da refeição via GPT-4o, calcula a dose de insulina bolus e salva a refeição no banco.

**Body (form-data)**
| Campo | Tipo | Obrigatório | Padrão |
|-------|------|-------------|--------|
| imagem | file (PNG, JPG, JPEG) | Sim | — |
| glicemia_atual | float (mg/dL) | Sim | — |
| glicemia_alvo | float (mg/dL) | Não | 100 |
| ratio_carb | float (g/U) | Não | 15 |
| fator_correcao | float (mg/dL por U) | Não | 40 |

**Resposta 200**
```json
{
  "message": "Cálculo realizado com sucesso.",
  "meal_id": 1,
  "analise_refeicao": {
    "refeicao_detectada": "Sim",
    "componentes": [
      { "nome": "Arroz branco", "porcao_g": 150, "carboidratos_g": 45 }
    ],
    "total_carboidratos_g": 45,
    "observacoes": "Refeição leve."
  },
  "calculo_insulina": {
    "bolus_refeicao_u": 3.0,
    "bolus_correcao_u": 2.0,
    "bolus_total_u": 5.0,
    "detalhes": {
      "total_carboidratos_g": 45,
      "glicemia_atual_mgdl": 180,
      "glicemia_alvo_mgdl": 100,
      "ratio_carb": 15,
      "fator_correcao": 40
    }
  }
}
```

**Erros**
| Código | Motivo |
|--------|--------|
| 400 | Nenhuma imagem enviada |
| 400 | glicemia_atual não informada |
| 400 | Parâmetros numéricos inválidos |
| 500 | Falha na análise com OpenAI |

---

### POST /api/meals
Salva uma refeição manualmente no banco.

**Body (JSON)**
```json
{
  "total_carboidratos_g": 60,
  "bolus_total_u": 4.0,
  "observation": "Almoço",
  "componentes": [
    { "nome": "Arroz", "porcao_g": 150, "carboidratos_g": 45 },
    { "nome": "Feijão", "porcao_g": 100, "carboidratos_g": 15 }
  ]
}
```

**Resposta 201**
```json
{
  "message": "Refeição salva com sucesso.",
  "meal_id": 1
}
```

**Erros**
| Código | Motivo |
|--------|--------|
| 400 | total_carboidratos_g ou bolus_total_u ausentes |

---

### GET /api/meals
Lista o histórico de refeições do usuário logado.

**Resposta 200**
```json
[
  {
    "id": 1,
    "total_carboidratos_g": 60,
    "bolus_total_u": 4.0,
    "observation": "Almoço",
    "created_at": "2026-03-19T15:00:00",
    "componentes": [
      { "nome": "Arroz", "porcao_g": 150, "carboidratos_g": 45 }
    ]
  }
]
```

---

### POST /api/glycemia
Registra uma medição de glicemia.

**Body (JSON)**
```json
{
  "valor_mgdl": 120
}
```

**Resposta 201**
```json
{
  "message": "Glicemia registrada com sucesso.",
  "id": 1
}
```

**Erros**
| Código | Motivo |
|--------|--------|
| 400 | valor_mgdl ausente |

---

### GET /api/glycemia
Lista o histórico de glicemia do usuário logado.

**Resposta 200**
```json
[
  {
    "id": 1,
    "valor_mgdl": 120,
    "created_at": "2026-03-19T15:00:00"
  }
]
```

---

### POST /upload_imagem
Faz upload de uma imagem e salva no servidor.

**Body (form-data)**
| Campo | Tipo | Obrigatório |
|-------|------|-------------|
| imagem | file (PNG, JPG, JPEG) | Sim |

**Resposta 201**
```json
{
  "message": "Imagem enviada e salva com sucesso!",
  "filename": "foto.jpg"
}
```

---

### POST /analisar_refeicao
Envia uma foto para o GPT-4o identificar alimentos e estimar carboidratos. Não salva no banco.

**Body (form-data)**
| Campo | Tipo | Obrigatório |
|-------|------|-------------|
| imagem | file (PNG, JPG, JPEG) | Sim |

**Resposta 200**
```json
{
  "message": "Análise da refeição concluída com sucesso.",
  "analysis": {
    "refeicao_detectada": "Sim",
    "componentes": [
      { "nome": "Arroz branco", "porcao_g": 150, "carboidratos_g": 45 }
    ],
    "total_carboidratos_g": 45,
    "observacoes": "Refeição leve."
  }
}
```

---

### GET /check_openai_connection
Verifica se a conexão com a API da OpenAI está funcionando.

**Resposta 200**
```json
{
  "status": "Conexão com OpenAI estabelecida com sucesso!"
}
```

---

### GET /test_chatgpt_command
Envia um prompt de texto ao ChatGPT e retorna a resposta.

**Query params**
| Parâmetro | Tipo | Obrigatório | Descrição |
|-----------|------|-------------|-----------|
| prompt | string | Não | Texto a enviar (padrão: "Qual o seu nome e quem te criou?") |

**Resposta 200**
```json
{
  "status": "success",
  "requested_prompt": "Qual a capital do Brasil?",
  "chatgpt_response": "A capital do Brasil é Brasília."
}
```
