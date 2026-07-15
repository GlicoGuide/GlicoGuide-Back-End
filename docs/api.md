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
  - [Refresh token](#post-apiauthrefresh)
  - [Exportar dados](#get-apiauthexportar-dados)
  - [Excluir conta](#delete-apiauthconta)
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
- [GlicoPoints](#glicopoints)
  - [Consultar pontos](#get-apipontos)
  - [Creditar meta concluída](#post-apipontosmeta)
- [Área Médica](#área-médica)
  - [Resumo clínico](#get-apimedicoresumo)
- [Erros](#tratamento-de-erros)
- [Tabela resumo](#tabela-resumo-de-rotas)

---

## Auth

### POST /api/auth/register

Cria um novo usuário. `consentimento` é obrigatório e representa o aceite da Política de Privacidade e dos Termos de Uso (inclui o envio de fotos/dados de saúde para análise por IA).

**Body**
```json
{
  "name": "João Silva",
  "email": "joao@email.com",
  "password": "123456",
  "consentimento": true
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
| 400 | Campo obrigatório ausente, email inválido ou `consentimento` ausente/falso |
| 409 | Email já cadastrado |

---

### POST /api/auth/login

Autentica e retorna o access token (curta duração) e o refresh token (usado para renovar o access token sem pedir senha de novo). Após 5 tentativas erradas seguidas, a conta fica bloqueada por 15 minutos.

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
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "name": "João Silva",
  "email": "joao@email.com"
}
```

**Erros**
| Status | Motivo |
|--------|--------|
| 400 | Campo obrigatório ausente |
| 401 | Email ou senha inválidos |
| 429 | Muitas tentativas — conta temporariamente bloqueada |

---

### POST /api/auth/refresh

Gera um novo access token a partir de um refresh token válido. Enviar o refresh token no header `Authorization`, não o access token.

**Headers**
```
Authorization: Bearer <refresh_token>
```

**Resposta 200**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

### GET /api/auth/exportar-dados

Retorna todos os dados pessoais do usuário logado (perfil, glicemia, refeições, pontos), para exercício do direito de portabilidade (LGPD art. 18).

**Resposta 200**
```json
{
  "usuario": { "name": "João Silva", "email": "joao@email.com", "consentimento_dados": true, "consentimento_data": "2026-07-15T10:00:00", "created_at": "2026-05-01T10:00:00" },
  "glicemia": [ { "valor_mgdl": 120, "created_at": "2026-07-10T08:00:00" } ],
  "refeicoes": [ { "total_carboidratos_g": 60, "bolus_total_u": 4.0, "componentes": [] } ],
  "pontos": [ { "evento": "glicemia", "pontos": 10, "created_at": "2026-07-10T08:00:00" } ]
}
```

---

### DELETE /api/auth/conta

Apaga permanentemente a conta e todos os dados associados (glicemia, refeições, pontos), para exercício do direito ao esquecimento (LGPD art. 18). Não tem volta.

**Resposta 200**
```json
{ "message": "Conta e dados excluídos com sucesso." }
```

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

## GlicoPoints

### GET /api/pontos

Retorna o total de pontos do usuário e os últimos 20 eventos.

**Resposta 200**
```json
{
  "total_pontos": 80,
  "historico": [
    { "evento": "meta", "pontos": 50, "created_at": "2026-07-15T09:00:00" },
    { "evento": "glicemia", "pontos": 10, "created_at": "2026-07-15T08:00:00" }
  ]
}
```

Eventos e pontuação: `glicemia` (+10, creditado ao registrar medição), `prato` (+20, creditado ao analisar refeição), `meta` (+50, creditado via `POST /api/pontos/meta`).

---

### POST /api/pontos/meta

Credita o evento `meta` — chamado pelo app quando o usuário marca uma meta como concluída.

**Resposta 201**
```json
{ "pontos_creditados": 50, "total_pontos": 130 }
```

---

## Área Médica

### GET /api/medico/resumo

Estatísticas clínicas do usuário logado, pra tela de Área Médica.

**Resposta 200**
```json
{
  "glicemia": {
    "total_medicoes": 20,
    "media_mgdl": 132.5,
    "tempo_no_alvo_pct": 75.0,
    "hba1c_estimada_pct": 6.2,
    "faixas": { "hipoglicemia": 1, "normal": 15, "alta": 4 }
  },
  "refeicoes": {
    "total": 8,
    "total_carboidratos_g": 420.0,
    "media_carboidratos_g": 52.5
  }
}
```

`hba1c_estimada_pct` usa a fórmula ADAG (Nathan et al., Diabetes Care 2008) a partir da glicemia média — é uma estimativa, não substitui exame de sangue. Campos vêm `null` quando não há medições suficientes.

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
| POST | `/api/auth/register` | Não | Cadastro (exige consentimento) |
| POST | `/api/auth/login` | Não | Login (retorna access + refresh token) |
| POST | `/api/auth/refresh` | Refresh token | Renova o access token |
| GET | `/api/auth/exportar-dados` | Sim | Exporta todos os dados do usuário |
| DELETE | `/api/auth/conta` | Sim | Exclui conta e dados permanentemente |
| POST | `/api/insulin/calcular` | Sim | Analisar foto + calcular insulina |
| POST | `/api/meals` | Sim | Salvar refeição manualmente |
| GET | `/api/meals` | Sim | Listar refeições |
| POST | `/api/glycemia` | Sim | Registrar glicemia (retorna alerta) |
| GET | `/api/glycemia` | Sim | Listar glicemia |
| POST | `/api/chat/mensagem` | Sim | Chat com Glico AI |
| GET | `/api/pontos` | Sim | Total e histórico de GlicoPoints |
| POST | `/api/pontos/meta` | Sim | Credita pontos por meta concluída |
| GET | `/api/medico/resumo` | Sim | Estatísticas clínicas + HbA1c estimada |
