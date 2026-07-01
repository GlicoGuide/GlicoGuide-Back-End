# GlicoGuide API — Referência

**Base URL dev:** `http://localhost:5001`
**Base URL prod:** `https://<app>.up.railway.app`
**Formato:** JSON (exceto uploads, que usam `multipart/form-data`)

---

## Autenticação

A API usa **JWT (JSON Web Token)**. O fluxo é:

1. Usuário faz login → API retorna um `token`
2. Todas as requisições protegidas enviam esse token no header:

```
Authorization: Bearer <token>
```

---

## Índice

- [Auth](#auth)
  - [Cadastro](#post-apiauthregister)
  - [Login](#post-apiauthlogin)
- [Insulina](#insulina)
  - [Analisar foto e calcular dose](#post-apiinsulincalcular)
- [Refeições](#refeições)
  - [Salvar manualmente](#post-apimeals)
  - [Listar histórico](#get-apimeals)
- [Glicemia](#glicemia)
  - [Registrar medição](#post-apiglycemia)
  - [Listar histórico](#get-apiglycemia)
- [Chat com IA](#chat-com-ia)
  - [Enviar mensagem](#post-apichatmensagem)
- [Erros](#tratamento-de-erros)
- [Tabela resumo](#tabela-resumo-de-rotas)

---

## Auth

### POST /api/auth/register

Cria um novo usuário.

**Body**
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
| Status | Motivo |
|--------|--------|
| 400 | Campo obrigatório ausente |
| 409 | Email já cadastrado |

---

### POST /api/auth/login

Autentica e retorna o token JWT.

**Body**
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
| Status | Motivo |
|--------|--------|
| 400 | Campo obrigatório ausente |
| 401 | Email ou senha inválidos |

---

## Insulina

### POST /api/insulin/calcular

**Rota principal do app.** Recebe a foto de uma refeição, usa GPT-4o para identificar alimentos e estimar carboidratos, e calcula a dose de insulina bolus.

> Envia como `multipart/form-data`, não como JSON.

**Campos do formulário**
| Campo | Tipo | Obrigatório | Padrão | Descrição |
|-------|------|-------------|--------|-----------|
| `imagem` | arquivo (PNG, JPG, JPEG) | Sim | — | Foto da refeição |
| `glicemia_atual` | número (mg/dL) | Sim | — | Glicemia medida agora |
| `glicemia_alvo` | número (mg/dL) | Não | 100 | Meta glicêmica |
| `ratio_carb` | número (g/U) | Não | 15 | Gramas de carbo por unidade de insulina |
| `fator_correcao` | número (mg/dL/U) | Não | 40 | Quanto 1U reduz a glicemia |
| `peso_prato_g` | número (g) | Não | — | Peso total do prato para calibrar estimativa da IA |

**Resposta 200**
```json
{
  "message": "Cálculo realizado com sucesso.",
  "meal_id": 1,
  "analise_refeicao": {
    "refeicao_detectada": "Sim",
    "componentes": [
      { "nome": "Arroz branco", "porcao_g": 150, "carboidratos_g": 45 },
      { "nome": "Feijão", "porcao_g": 100, "carboidratos_g": 15 }
    ],
    "total_carboidratos_g": 60,
    "observacoes": "Refeição balanceada."
  },
  "calculo_insulina": {
    "bolus_refeicao_u": 4.0,
    "bolus_correcao_u": 2.0,
    "bolus_total_u": 6.0,
    "detalhes": {
      "total_carboidratos_g": 60,
      "glicemia_atual_mgdl": 180,
      "glicemia_alvo_mgdl": 100,
      "peso_prato_g": 350,
      "ratio_carb": 15,
      "fator_correcao": 40
    }
  }
}
```

**Erros**
| Status | Motivo |
|--------|--------|
| 400 | Imagem ou `glicemia_atual` não enviados |
| 400 | Valores numéricos inválidos |
| 500 | Falha na análise com a IA |

**Exemplo (React Native)**
```ts
const form = new FormData();
form.append('imagem', { uri: imagemUri, type: 'image/jpeg', name: 'prato.jpg' } as any);
form.append('glicemia_atual', '180');
form.append('peso_prato_g', '350');   // opcional

const res = await fetch(`${BASE_URL}/api/insulin/calcular`, {
  method: 'POST',
  headers: { Authorization: `Bearer ${token}` },
  body: form,
});
const data = await res.json();
// data.calculo_insulina.bolus_total_u → dose total
```

---

## Refeições

### POST /api/meals

Salva uma refeição manualmente (sem foto/IA).

**Body**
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

| Campo | Tipo | Obrigatório |
|-------|------|-------------|
| `total_carboidratos_g` | número | Sim |
| `bolus_total_u` | número | Sim |
| `observation` | string | Não |
| `componentes` | array | Não |

**Resposta 201**
```json
{
  "message": "Refeição salva com sucesso.",
  "meal_id": 1
}
```

---

### GET /api/meals

Retorna o histórico de refeições do usuário logado.

**Resposta 200**
```json
[
  {
    "id": 1,
    "total_carboidratos_g": 60,
    "bolus_total_u": 4.0,
    "glicemia_atual_mgdl": 180,
    "peso_prato_g": 350,
    "observation": "Almoço",
    "created_at": "2026-03-19T15:00:00",
    "componentes": [
      { "nome": "Arroz", "porcao_g": 150, "carboidratos_g": 45 }
    ]
  }
]
```

---

## Glicemia

### POST /api/glycemia

Registra uma medição de glicemia. A resposta inclui um campo `alerta` com a classificação clínica do valor.

**Body**
```json
{
  "valor_mgdl": 320
}
```

**Resposta 201**
```json
{
  "id": 42,
  "valor_mgdl": 320,
  "created_at": "2026-05-15T15:00:00",
  "alerta": {
    "nivel": "critica",
    "mensagem": "Glicemia muito alta (320 mg/dL). Verifique com seu médico."
  }
}
```

**Faixas de alerta**
| Faixa (mg/dL) | Nível | Descrição |
|---|---|---|
| < 70 | `hipoglicemia` | Glicemia muito baixa — risco imediato |
| 70 – 99 | `normal` | Normal em jejum |
| 100 – 180 | `atencao` | Aceitável pós-refeição |
| 181 – 250 | `alta` | Hiperglicemia moderada |
| > 250 | `critica` | Hiperglicemia severa — risco alto |

**Erros**
| Status | Motivo |
|--------|--------|
| 400 | `valor_mgdl` ausente ou inválido |

---

### GET /api/glycemia

Retorna o histórico de glicemia do usuário logado.

**Resposta 200**
```json
[
  {
    "id": 1,
    "valor_mgdl": 120,
    "created_at": "2026-03-19T15:00:00",
    "alerta": {
      "nivel": "atencao",
      "mensagem": "Glicemia dentro do aceitável pós-refeição."
    }
  }
]
```

---

## Chat com IA

### POST /api/chat/mensagem

Envia uma mensagem ao Glico AI. O modelo usa GPT-4o com contexto de saúde do usuário (glicemia recente e refeições) para personalizar as respostas.

**Body**
```json
{
  "mensagem": "Posso comer massa hoje à noite?",
  "historico": [
    { "role": "user", "content": "Minha glicemia estava 180 antes do almoço." },
    { "role": "assistant", "content": "Entendido! Vou considerar isso nas minhas respostas." }
  ]
}
```

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|-----------|
| `mensagem` | string | Sim | Mensagem atual do usuário |
| `historico` | array | Não | Histórico da conversa para contexto |

**Resposta 200**
```json
{
  "resposta": "Com a sua glicemia de 180 antes do almoço, massas podem elevar bastante. Prefira porções pequenas (100–150g) e combine com proteína para reduzir o pico glicêmico."
}
```

**Erros**
| Status | Motivo |
|--------|--------|
| 400 | `mensagem` ausente |
| 500 | Falha ao obter resposta da IA |

**Exemplo (React Native)**
```ts
const res = await fetch(`${BASE_URL}/api/chat/mensagem`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${token}`,
  },
  body: JSON.stringify({
    mensagem: 'Posso comer massa hoje à noite?',
    historico: historicoAtual,
  }),
});
const { resposta } = await res.json();
```

---

## Tratamento de erros

Padrão de resposta para todos os erros:

```json
{ "message": "Descrição do erro." }
```

Handler sugerido no React Native:

```ts
async function apiRequest<T>(path: string, options: RequestInit = {}): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, {
    ...options,
    headers: {
      ...(options.headers as Record<string, string>),
      ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
    },
  });

  const data = await res.json();

  if (!res.ok) {
    throw new Error(data.message || `Erro ${res.status}`);
  }

  return data as T;
}
```

---

## Tabela resumo de rotas

| Método | Rota | Auth | Descrição |
|--------|------|------|-----------|
| POST | `/api/auth/register` | Não | Cadastro |
| POST | `/api/auth/login` | Não | Login (retorna token JWT) |
| POST | `/api/insulin/calcular` | Sim | Analisar foto + calcular insulina |
| POST | `/api/meals` | Sim | Salvar refeição manualmente |
| GET | `/api/meals` | Sim | Listar refeições |
| POST | `/api/glycemia` | Sim | Registrar glicemia (retorna alerta) |
| GET | `/api/glycemia` | Sim | Listar glicemia |
| POST | `/api/chat/mensagem` | Sim | Chat com Glico AI |
