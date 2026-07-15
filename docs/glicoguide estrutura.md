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
│   ├── auth.py             → cadastro, login, refresh token, exportar/excluir conta
│   ├── glycemia.py         → GET/POST /api/glycemia
│   ├── meals.py            → GET/POST /api/meals
│   ├── insulin.py          → POST /api/insulin/calcular (rota principal: foto → IA → bolus)
│   ├── chat.py             → POST /api/chat/mensagem
│   ├── pontos.py           → GlicoPoints (total, histórico, crédito por meta)
│   └── medico.py           → GET /api/medico/resumo (estatísticas clínicas)
│
├── models/                 → Modelos do banco de dados (SQLAlchemy ORM)
│   ├── user.py             → Tabela users (senha hasheada, consentimento LGPD, controle de login)
│   ├── meal.py             → Tabelas meals e meals_items
│   ├── glycemia.py         → Tabela glycemia_records
│   └── pontos.py           → Tabela pontos_eventos
│
├── services/               → Lógica de negócio desacoplada das rotas
│   ├── openai_service.py   → Integração GPT-4o: análise de imagem, chat, conexão
│   ├── insulin_service.py  → Cálculo de bolus (refeição + correção)
│   └── image_service.py    → Upload e salvamento de imagens no disco (não usado — fotos não são persistidas)
│
├── migrations/             → Histórico de migrações Alembic (uma cadeia linear, um head só)
│
├── tests/                  → Testes automatizados (pytest, banco SQLite em memória)
│
└── docs/                   → Documentação
    ├── api.md              → Referência completa da API com exemplos
    ├── conceitos.md        → Conceitos técnicos aplicados no projeto
    └── glicoguide estrutura.md  → Este arquivo
```

### Banco de dados

| Tabela | Descrição |
|---|---|
| `users` | Usuários com senha hasheada, consentimento LGPD e controle de tentativas de login |
| `meals` | Refeições analisadas pela IA ou inseridas manualmente |
| `meals_items` | Itens individuais de cada refeição (nome, porção, carboidratos) |
| `glycemia_records` | Registros de glicemia do usuário |
| `pontos_eventos` | Histórico de eventos de GlicoPoints |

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
│   │   ├── AuthContext.tsx     → Estado de autenticação: user, token, refresh token, signIn/signUp/signOut, restaura sessão do Keychain
│   │   └── ThemeContext.tsx    → Tema claro/escuro com makeStyles
│   │
│   ├── navigation/
│   │   ├── AppNavigator.tsx    → Raiz: se autenticado → MainTabs, senão → LoginScreen
│   │   └── HomeStack.tsx       → Stack das sub-telas acessadas a partir da Home
│   │
│   ├── screens/                → Uma tela por arquivo
│   │   ├── LoginScreen.tsx     → Login e Cadastro (tab toggle), checkbox de consentimento LGPD
│   │   ├── HomeScreen.tsx      → Dashboard: stats glicemia + banner de alerta + grid de ações
│   │   ├── ProfileScreen.tsx   → Perfil, GlicoPoints real, tema, política/termos, exportar/excluir dados, signOut
│   │   ├── DadosScreen.tsx     → Gráfico e histórico de glicemia com alerta clínico por medição
│   │   ├── ChatScreen.tsx      → Chat com Glico AI (integrado com /api/chat/mensagem)
│   │   ├── AnaliseDePratoScreen.tsx → Câmera + análise GPT-4o + cálculo de insulina
│   │   ├── RelatorioMensalScreen.tsx → Relatório mensal com navegação mês a mês
│   │   ├── LembretesScreen.tsx → Lembretes de medicação/medição + notificação local real (notifee)
│   │   ├── MinhasMetasScreen.tsx   → Metas fixas e personalizadas, credita GlicoPoints ao concluir
│   │   ├── DiarioScreen.tsx    → Diário com 5 níveis de humor
│   │   ├── ContarCarboScreen.tsx   → Contador manual + histórico agrupado por dia
│   │   ├── LojaGlicoScreen.tsx → Loja de recompensas com saldo real de GlicoPoints
│   │   └── AreaMedicaScreen.tsx → Stats clínicos reais (via /api/medico/resumo)
│   │
│   ├── components/
│   │   └── LegalModal.tsx      → Modal com o texto da Política de Privacidade e dos Termos de Uso
│   │
│   ├── services/
│   │   ├── api.ts              → Cliente HTTP: BASE_URL por ambiente, Bearer token, refresh automático em 401
│   │   ├── storage.ts          → Dados locais (lembretes, diário, metas, histórico de carbo) — cifrados
│   │   ├── secureStorage.ts    → Camada de criptografia (AES via crypto-js, chave no Keychain)
│   │   └── notifications.ts    → Agendamento de notificações locais dos lembretes (notifee)
│   │
│   ├── utils/
│   │   └── alerta.ts           → Estilo (cor/ícone/label) por nível de alerta de glicemia
│   │
│   └── theme/
│       └── themes.ts           → darkTheme e lightTheme
│
├── android/                    → Projeto Android nativo
├── ios/                        → Projeto iOS nativo
├── __tests__/, jest.config.js, jest.setup.js → testes com Jest (mocks de AsyncStorage/Keychain/notifee)
│
├── README.md                   → Visão geral e comandos rápidos
├── PROJETO.md                  → Status de implementação e roadmap
├── BACKEND.md                  → Referência do backend do ponto de vista do app
├── LGPD.md                     → Conformidade com a LGPD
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
| `exportarDados` | GET | `/api/auth/exportar-dados` |
| `excluirConta` | DELETE | `/api/auth/conta` |
| `getGlicemia` | GET | `/api/glycemia` |
| `registrarGlicemia` | POST | `/api/glycemia` |
| `getMeals` | GET | `/api/meals` |
| `analisarPrato` | POST | `/api/insulin/calcular` |
| `enviarMensagemChat` | POST | `/api/chat/mensagem` |
| `getPontos` | GET | `/api/pontos` |
| `creditarPontosMeta` | POST | `/api/pontos/meta` |
| `getResumoMedico` | GET | `/api/medico/resumo` |

Renovação de token (`/api/auth/refresh`) acontece automaticamente dentro do cliente HTTP, não é chamada diretamente pelas telas.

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
| Storage local | AsyncStorage 2.1.2 cifrado com crypto-js (AES) + chave no Keychain |
| Sessão | react-native-keychain (access + refresh token) |
| Notificações | @notifee/react-native (lembretes locais) |
| API client | Fetch nativo, com renovação automática de token em 401 |
| Testes (app) | Jest + React Test Renderer |
| Backend | Python 3.13 + Flask |
| ORM | SQLAlchemy 2.0 + Flask-Migrate |
| Banco de dados | PostgreSQL (SQLite em memória nos testes) |
| Autenticação | JWT com access + refresh token (Flask-JWT-Extended) |
| IA | OpenAI GPT-4o (visão) |
| Testes (backend) | pytest |
| CI | GitHub Actions (um workflow em cada repositório) |
| Infraestrutura | Docker + Docker Compose |
| Deploy (previsto) | Railway |
