

# GlicoGuide Server

API Flask para gerenciamento de diabetes. Analisa fotos de refeições via GPT-4o, estima carboidratos e calcula dose de insulina bolus.

---

## Stack

- **Python 3.13** + **Flask**
- **PostgreSQL** + **SQLAlchemy** + **Flask-Migrate**
- **OpenAI GPT-4o** para análise de imagens
- **JWT** para autenticação
- **Docker** + **Docker Compose**

---

## Estrutura do Projeto

```
glicoguide-server/
├── app.py                  # Ponto de entrada e configuração
├── config.py               # Configurações (DB, JWT)
├── extensions.py           # Instância do SQLAlchemy (evita import circular)
├── models/
│   ├── user.py             # Model de usuário
│   ├── meal.py             # Models de refeição e itens
│   └── glycemia.py         # Model de registro de glicemia
├── blueprints/
│   ├── auth.py             # Rotas de autenticação (register/login)
│   ├── meals.py            # Rotas de refeições (CRUD)
│   ├── glycemia.py         # Rotas de glicemia (CRUD)
│   └── insulin.py          # Análise de refeição + cálculo de insulina
├── services/
│   ├── openai_service.py   # Integração com GPT-4o
│   ├── insulin_service.py  # Cálculo de bolus de insulina
│   └── image_service.py    # Upload de imagens
├── migrations/             # Histórico de migrations do banco
├── Dockerfile              # Imagem da aplicação
├── docker-compose.yml      # App + PostgreSQL
└── .env                    # Variáveis de ambiente (não versionar)
```

---

## Variáveis de Ambiente (.env)

```
OPENAI_API_KEY=sua_chave_openai
DATABASE_URL=postgresql://glicoguide_user:senha@db:5432/glicoguide
JWT_SECRET_KEY=sua_chave_jwt
POSTGRES_USER=glicoguide_user
POSTGRES_PASSWORD=sua_senha
POSTGRES_DB=glicoguide
```

---

## Como rodar com Docker

> **Pré-requisito:** ter [Docker](https://www.docker.com/products/docker-desktop) instalado. Não precisa instalar Python nem PostgreSQL — tudo roda dentro do container.

```bash
# 1. Clonar o repositório
git clone git@github.com:WillianAsouz4/Back-endglicoguide.git
cd Back-endglicoguide

# 2. Subir tudo (app + PostgreSQL)
docker-compose up --build
```

O que acontece automaticamente:
- PostgreSQL sobe na porta `5432`
- Migrations são aplicadas
- Servidor Flask inicia na porta `5001`

Servidor disponível em `http://localhost:5001`

Para rodar em segundo plano:
```bash
docker-compose up --build -d
```

Para parar:
```bash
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

# Rodar migrations
flask --app app db upgrade

# Iniciar servidor
flask --app app run --port 5001
```

---

## Rotas disponíveis

### Públicas
| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Boas-vindas |
| GET | `/info` | Informações do app |
| POST | `/api/auth/register` | Cadastro de usuário |
| POST | `/api/auth/login` | Login, retorna token JWT |

### Protegidas (requerem `Authorization: Bearer <token>`)
| Método | Rota | Descrição |
|--------|------|-----------|
| POST | `/api/insulin/calcular` | Analisa refeição via GPT-4o e calcula insulina |
| POST | `/api/meals` | Salva refeição manualmente no banco |
| GET | `/api/meals` | Histórico de refeições do usuário |
| POST | `/api/glycemia` | Registra medição de glicemia |
| GET | `/api/glycemia` | Histórico de glicemia do usuário |
| POST | `/upload_imagem` | Upload de imagem |
| POST | `/analisar_refeicao` | Analisa refeição sem salvar |
| GET | `/check_openai_connection` | Verifica conexão com OpenAI |
| GET | `/test_chatgpt_command` | Testa comando no ChatGPT |

---

## Banco de Dados

### Tabelas
- `users` — usuários com senha hasheada
- `meals` — refeições analisadas
- `meals_items` — itens individuais de cada refeição
- `glycemia_records` — registros de glicemia
