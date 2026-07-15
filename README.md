# GlicoGuide Server

API Flask para gerenciamento de diabetes. Analisa fotos de refeições via GPT-4o, estima carboidratos e calcula dose de insulina bolus.

---

## Stack

- **Python 3.13** + **Flask**
- **PostgreSQL** + **SQLAlchemy** + **Flask-Migrate**
- **OpenAI GPT-4o** para análise de imagens e chat
- **JWT** para autenticação
- **Docker** + **Docker Compose**

---

## Estrutura do Projeto

```
Back-endglicoguide/
├── app.py                  → Ponto de entrada e configuração
├── config.py               → Configurações (DB, JWT) lidas do .env
├── extensions.py           → Instância única do SQLAlchemy
├── requirements.txt        → Dependências Python
├── Dockerfile              → Imagem da aplicação
├── docker-compose.yml      → App + PostgreSQL
├── entrypoint.sh           → Inicialização do container (aplica migrations)
│
├── blueprints/
│   ├── auth.py             → /api/auth/* (cadastro, login, refresh, exportar/excluir conta)
│   ├── glycemia.py         → /api/glycemia
│   ├── meals.py            → /api/meals
│   ├── insulin.py          → /api/insulin/calcular
│   ├── chat.py             → /api/chat/mensagem
│   ├── pontos.py           → /api/pontos (GlicoPoints)
│   └── medico.py           → /api/medico/resumo
│
├── models/
│   ├── user.py             → Tabela users
│   ├── meal.py             → Tabelas meals e meals_items
│   ├── glycemia.py         → Tabela glycemia_records
│   └── pontos.py           → Tabela pontos_eventos
│
├── services/
│   ├── openai_service.py   → GPT-4o: análise de imagem + chat
│   ├── insulin_service.py  → Cálculo de bolus
│   └── image_service.py    → Upload de imagens (não usado atualmente — fotos não são persistidas)
│
├── migrations/             → Histórico de migrações Alembic
│
├── tests/                  → Testes automatizados (pytest)
│
└── docs/
    ├── api.md              → Referência completa da API
    ├── conceitos.md        → Conceitos técnicos do projeto
    └── glicoguide estrutura.md → Arquitetura completa
```

---

## Variáveis de Ambiente (`.env`)

```env
OPENAI_API_KEY=sua_chave_openai
DATABASE_URL=postgresql://glicoguide_user:senha@db:5432/glicoguide
JWT_SECRET_KEY=sua_chave_jwt_longa_e_secreta
POSTGRES_USER=glicoguide_user
POSTGRES_PASSWORD=sua_senha
POSTGRES_DB=glicoguide
```

---

## Como rodar com Docker

> **Pré-requisito:** ter [Docker](https://www.docker.com/products/docker-desktop) instalado.

```bash
# 1. Clonar o repositório
git clone git@github.com:WillianAsouz4/Back-endglicoguide.git
cd Back-endglicoguide

# 2. Copiar e preencher as variáveis de ambiente
cp .env.example .env   # edite com suas chaves

# 3. Subir tudo (app + PostgreSQL)
docker-compose up --build
```

O que acontece automaticamente:
- PostgreSQL sobe na porta `5432`
- Migrations são aplicadas via `entrypoint.sh`
- Servidor Flask inicia na porta `5001`

Servidor disponível em `http://localhost:5001`

```bash
# Rodar em segundo plano
docker-compose up --build -d

# Ver logs
docker-compose logs -f

# Parar
docker-compose down
```

---

## Como rodar localmente (sem Docker)

```bash
# Criar e ativar venv
python3.13 -m venv .venv
source .venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Aplicar migrations
flask --app app db upgrade

# Iniciar servidor
flask --app app run --port 5001
```

---

## Rotas da API

### Públicas
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Boas-vindas |
| GET | `/info` | Informações do app |
| POST | `/api/auth/register` | Cadastro de usuário (exige `consentimento: true`) |
| POST | `/api/auth/login` | Login → retorna access + refresh token (bloqueia após 5 tentativas erradas) |

### Protegidas (`Authorization: Bearer <token>`)
| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/api/auth/refresh` | Renova o access token a partir do refresh token |
| GET | `/api/auth/exportar-dados` | Exporta todos os dados do usuário (LGPD) |
| DELETE | `/api/auth/conta` | Exclui a conta e todos os dados (LGPD) |
| POST | `/api/insulin/calcular` | Analisa foto com GPT-4o e calcula insulina |
| GET | `/api/meals` | Histórico de refeições |
| POST | `/api/meals` | Salvar refeição manualmente |
| GET | `/api/glycemia` | Histórico de glicemia |
| POST | `/api/glycemia` | Registrar glicemia (retorna alerta clínico) |
| POST | `/api/chat/mensagem` | Chat com Glico AI |
| GET | `/api/pontos` | Total e histórico de GlicoPoints |
| POST | `/api/pontos/meta` | Credita pontos por meta concluída |
| GET | `/api/medico/resumo` | Estatísticas clínicas (HbA1c estimada, tempo no alvo etc) |

Para detalhes completos de cada endpoint (body, resposta, erros, exemplos), consulte [`docs/api.md`](./docs/api.md).

---

## Banco de Dados

| Tabela | Descrição |
|--------|-----------|
| `users` | Usuários com senha hasheada, consentimento LGPD e controle de tentativas de login |
| `meals` | Refeições analisadas ou inseridas manualmente |
| `meals_items` | Itens individuais de cada refeição |
| `glycemia_records` | Registros de glicemia |
| `pontos_eventos` | Histórico de eventos de GlicoPoints |

---

## Testes

```bash
pip install -r requirements-dev.txt
pytest -v
```

Cobre autenticação (cadastro, login, rate-limit, refresh token), classificação de glicemia, cálculo de bolus, GlicoPoints e o resumo médico. Roda em SQLite em memória, não precisa de Postgres. CI configurado em `.github/workflows/ci.yml`.

---

## Documentação

- [`docs/api.md`](./docs/api.md) — referência completa da API com exemplos
- [`docs/glicoguide estrutura.md`](./docs/glicoguide%20estrutura.md) — arquitetura dos dois projetos
- [`docs/conceitos.md`](./docs/conceitos.md) — conceitos técnicos aplicados
