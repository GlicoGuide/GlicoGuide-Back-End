# GlicoGuide — Estrutura do Projeto

Visão geral da arquitetura dos dois repositórios que compõem o GlicoGuide.

---

## Repositórios

| Repositório | Tecnologia | Descrição |
|---|---|---|
| `Back-endglicoguide` | Python / Flask | API REST + integração GPT-4o |
| `glicoguideapp` | React Native / TypeScript | App mobile iOS e Android |

---

## Back-end (`Back-endglicoguide`)

```
Back-endglicoguide/
├── app.py                  → Ponto de entrada: registra blueprints, inicializa extensões
├── config.py               → Configurações lidas do .env (DATABASE_URL, JWT_SECRET_KEY)
├── extensions.py           → Instância única do SQLAlchemy (evita import circular)
├── requirements.txt        → Dependências Python
├── Dockerfile              → Imagem da aplicação
├── docker-compose.yml      → Orquestração: Flask (porta 5001) + PostgreSQL (porta 5432)
├── entrypoint.sh           → Script de inicialização do container (aplica migrations)
│
├── blueprints/             → Rotas da API organizadas por domínio
│   ├── auth.py             → POST /api/auth/register, POST /api/auth/login
│   ├── glycemia.py         → GET/POST /api/glycemia
│   ├── meals.py            → GET/POST /api/meals
│   └── insulin.py          → POST /api/insulin/calcular (rota principal: foto → IA → bolus)
│
├── models/                 → Modelos do banco de dados (SQLAlchemy ORM)
│   ├── user.py             → Tabela users (id, name, email, password_hash, created_at)
│   ├── meal.py             → Tabelas meals e meals_items
│   └── glycemia.py         → Tabela glycemia_records
│
├── services/               → Lógica de negócio desacoplada das rotas
│   ├── openai_service.py   → Integração GPT-4o: análise de imagem, chat, conexão
│   ├── insulin_service.py  → Cálculo de bolus (refeição + correção)
│   └── image_service.py    → Upload e salvamento de imagens no disco
│
├── migrations/             → Histórico de migrações Alembic
│   └── versions/
│       ├── 98fa480c5e8f_criar_tabela_users.py
│       ├── af8d7394b867_adicionar_senha_ao_usuario.py
│       └── ba8a0c5d04e4_criar_tabelas_meal_e_glycemia.py
│
└── docs/                   → Documentação
    ├── api.md              → Referência completa da API com exemplos
    ├── conceitos.md        → Conceitos técnicos aplicados no projeto
    └── glicoguide estrutura.md  → Este arquivo
```

### Banco de dados

| Tabela | Descrição |
|---|---|
| `users` | Usuários com senha hasheada (Werkzeug) |
| `meals` | Refeições analisadas pela IA ou inseridas manualmente |
| `meals_items` | Itens individuais de cada refeição (nome, porção, carboidratos) |
| `glycemia_records` | Registros de glicemia do usuário |

### Fluxo principal (análise de prato)

```
App envia foto + glicemia_atual
        ↓
POST /api/insulin/calcular
        ↓
openai_service → GPT-4o analisa imagem
        ↓
Retorna JSON: componentes + carboidratos por item
        ↓
insulin_service → calcula bolus de refeição + correção
        ↓
Salva Meal + MealItems no banco
        ↓
Retorna análise completa + dose de insulina para o app
```

---

## App Mobile (`glicoguideapp`)

```
glicoguideapp/
├── App.tsx                     → Entry point
├── index.js                    → Registro do componente raiz
│
├── src/
│   ├── context/
│   │   ├── AuthContext.tsx     → Estado de autenticação (user, token, signIn, signUp, signOut)
│   │   └── ThemeContext.tsx    → Tema claro/escuro com makeStyles
│   │
│   ├── navigation/
│   │   ├── AppNavigator.tsx    → Raiz: se autenticado → MainTabs, senão → LoginScreen
│   │   └── HomeStack.tsx       → Stack das sub-telas acessadas a partir da Home
│   │
│   ├── screens/                → Uma tela por arquivo
│   │   ├── LoginScreen.tsx     → Login e Cadastro (tab toggle)
│   │   ├── HomeScreen.tsx      → Dashboard: stats glicemia + grid de ações
│   │   ├── ProfileScreen.tsx   → Perfil, GlicoPoints, toggle tema, signOut
│   │   ├── DadosScreen.tsx     → Gráfico e histórico de glicemia (7 dias)
│   │   ├── ChatScreen.tsx      → Interface de chat com Glico AI (integração pendente)
│   │   ├── AnaliseDePratoScreen.tsx → Câmera + análise GPT-4o + cálculo de insulina
│   │   ├── RelatorioMensalScreen.tsx → Relatório mensal com navegação mês a mês
│   │   ├── LembretesScreen.tsx → Lembretes de medicação/medição (AsyncStorage)
│   │   ├── MinhasMetasScreen.tsx   → Metas fixas e personalizadas (AsyncStorage)
│   │   ├── DiarioScreen.tsx    → Diário com 5 níveis de humor (AsyncStorage)
│   │   ├── ContarCarboScreen.tsx   → Contador manual + histórico agrupado por dia
│   │   ├── LojaGlicoScreen.tsx → Loja de gamificação (mock)
│   │   └── AreaMedicaScreen.tsx → Stats clínicos (mock)
│   │
│   ├── services/
│   │   ├── api.ts              → Cliente HTTP: BASE_URL por ambiente, token Bearer, funções tipadas
│   │   └── storage.ts          → AsyncStorage: lembretes, diário, metas, histórico de carbo
│   │
│   └── theme/
│       └── themes.ts           → darkTheme e lightTheme
│
├── android/                    → Projeto Android nativo
├── ios/                        → Projeto iOS nativo
│
├── README.md                   → Visão geral e comandos rápidos
├── PROJETO.md                  → Status de implementação e roadmap
├── BACKEND.md                  → Tarefas pendentes do backend
└── SETUP.md                    → Setup detalhado em novo computador
```

### Navegação

```
AppNavigator (RootStack)
├── LoginScreen          → tela de entrada (sem autenticação)
└── MainTabs (5 abas)
    ├── Início (HomeStack)
    │   ├── HomeScreen
    │   ├── AnaliseDePratoScreen
    │   ├── ContarCarboScreen
    │   ├── LembretesScreen
    │   ├── MinhasMetasScreen
    │   ├── DiarioScreen
    │   ├── RelatorioMensalScreen
    │   ├── LojaGlicoScreen
    │   └── AreaMedicaScreen
    ├── Dados → DadosScreen
    ├── Chat  → ChatScreen
    ├── Saúde → (agrupado)
    └── Perfil → ProfileScreen
```

### Serviços da API (`src/services/api.ts`)

| Função | Método | Rota |
|---|---|---|
| `login` | POST | `/api/auth/login` |
| `register` | POST | `/api/auth/register` |
| `getGlicemia` | GET | `/api/glycemia` |
| `registrarGlicemia` | POST | `/api/glycemia` |
| `getMeals` | GET | `/api/meals` |
| `analisarPrato` | POST | `/api/insulin/calcular` |

---

## Variáveis de Ambiente

### Backend (`.env`)

```env
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql://glicoguide_user:senha@db:5432/glicoguide
JWT_SECRET_KEY=chave-secreta-longa
POSTGRES_USER=glicoguide_user
POSTGRES_PASSWORD=senha
POSTGRES_DB=glicoguide
```

### Mobile (`src/services/api.ts`)

```ts
const DEV_URL  = 'http://<IP_DO_MAC>:5001';   // atualizar conforme rede
const PROD_URL = 'https://...railway.app';     // atualizar após deploy
```

---

## Stack Completa

| Camada | Tecnologia |
|---|---|
| App mobile | React Native 0.84.1 + TypeScript |
| Navegação | React Navigation 7 |
| Estado | Context API (AuthContext, ThemeContext) |
| Storage local | AsyncStorage 2.1.2 |
| API client | Fetch nativo |
| Backend | Python 3.13 + Flask |
| ORM | SQLAlchemy 2.0 + Flask-Migrate |
| Banco de dados | PostgreSQL |
| Autenticação | JWT (Flask-JWT-Extended) |
| IA | OpenAI GPT-4o (visão) |
| Infraestrutura | Docker + Docker Compose |
| Deploy (previsto) | Railway |
