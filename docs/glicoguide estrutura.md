GlicoFoto - Estrutura de Arquivos do Projeto

glicofoto/
│
├── docs/                                    # Documentação do projeto
│   ├── pesquisa_de_mercado.md
│   ├── prd_diabetes_app.md
│   ├── system_design.md
│   ├── architect.plantuml
│   ├── class_diagram.plantuml
│   ├── sequence_diagram.plantuml
│   ├── er_diagram.plantuml
│   ├── ui_navigation.plantuml
│   └── file_tree.md
│
├── backend/                                 # Flask API Service
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── gunicorn.conf.py
│   ├── .env.example
│   ├── .flaskenv
│   │
│   ├── app/
│   │   ├── __init__.py                      # Flask app factory (create_app)
│   │   ├── config.py                        # Configurações (dev, staging, prod)
│   │   ├── extensions.py                    # Inicialização: db, migrate, jwt, redis, ma
│   │   │
│   │   ├── models/                          # SQLAlchemy Models
│   │   │   ├── __init__.py
│   │   │   ├── user.py                      # User model
│   │   │   ├── food.py                      # Food, FoodCategory models
│   │   │   ├── meal.py                      # Meal, MealItem models
│   │   │   ├── favorite.py                  # UserFavorite model
│   │   │   ├── feedback.py                  # RecognitionFeedback model
│   │   │   └── glycemia.py                  # GlycemiaRecord model
│   │   │
│   │   ├── schemas/                         # Marshmallow Schemas
│   │   │   ├── __init__.py
│   │   │   ├── auth_schema.py               # Register, Login schemas
│   │   │   ├── user_schema.py               # Profile schemas
│   │   │   ├── food_schema.py               # Food CRUD schemas
│   │   │   ├── meal_schema.py               # Meal CRUD schemas
│   │   │   └── recognition_schema.py        # Recognition result schemas
│   │   │
│   │   ├── blueprints/                      # Flask Blueprints (Routes)
│   │   │   ├── __init__.py
│   │   │   ├── auth.py                      # /api/v1/auth/*
│   │   │   ├── users.py                     # /api/v1/users/*
│   │   │   ├── foods.py                     # /api/v1/foods/*
│   │   │   ├── meals.py                     # /api/v1/meals/*
│   │   │   └── recognize.py                 # /api/v1/recognize/*
│   │   │
│   │   ├── services/                        # Business Logic Layer
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py              # Registro, login, JWT, password reset
│   │   │   ├── user_service.py              # CRUD de perfil
│   │   │   ├── food_service.py              # CRUD de alimentos, busca, favoritos
│   │   │   ├── meal_service.py              # CRUD de refeições, resumos
│   │   │   ├── recognition_service.py       # Pipeline de reconhecimento de imagem
│   │   │   └── nutrition_service.py         # Seed TACO/USDA, cálculos nutricionais
│   │   │
│   │   ├── ai/                              # Camada de IA/ML
│   │   │   ├── __init__.py
│   │   │   ├── food_classifier.py           # MobileNetV2 fine-tuned
│   │   │   ├── multi_detector.py            # YOLOv8 fine-tuned
│   │   │   ├── image_preprocessor.py        # Resize, normalize, to_tensor
│   │   │   └── models/                      # Arquivos de modelo (.pt, .onnx)
│   │   │       ├── food_classifier_v1.pt
│   │   │       └── food_detector_v1.pt
│   │   │
│   │   ├── utils/                           # Utilitários
│   │   │   ├── __init__.py
│   │   │   ├── s3_client.py                 # Upload/download de imagens AWS S3
│   │   │   ├── email_service.py             # Envio de emails (recuperação de senha)
│   │   │   ├── decorators.py                # Custom decorators (rate limit, etc.)
│   │   │   └── helpers.py                   # Funções auxiliares
│   │   │
│   │   └── errors/                          # Error handlers
│   │       ├── __init__.py
│   │       └── handlers.py                  # Custom error responses (400, 401, 404, 500)
│   │
│   ├── migrations/                          # Flask-Migrate (Alembic)
│   │   └── versions/
│   │
│   ├── seeds/                               # Dados iniciais
│   │   ├── taco_data.csv                    # Tabela TACO exportada
│   │   ├── usda_complement.json             # Dados USDA complementares
│   │   ├── categories.json                  # Categorias de alimentos
│   │   └── seed_database.py                 # Script de seed
│   │
│   └── tests/                               # Testes (pytest)
│       ├── __init__.py
│       ├── conftest.py                      # Fixtures (app, client, db, auth headers)
│       ├── test_auth.py
│       ├── test_foods.py
│       ├── test_meals.py
│       ├── test_recognition.py
│       └── test_models.py
│
├── mobile/                                  # React Native App
│   ├── package.json
│   ├── tsconfig.json
│   ├── babel.config.js
│   ├── metro.config.js
│   ├── app.json
│   ├── .env.example
│   │
│   ├── src/
│   │   ├── App.tsx                          # Entry point
│   │   │
│   │   ├── navigation/                      # React Navigation
│   │   │   ├── AppNavigator.tsx             # Root navigator (Auth + Main)
│   │   │   ├── AuthStack.tsx                # Login, Register, ForgotPassword
│   │   │   ├── MainTabs.tsx                 # Tab navigator (Home, Camera, Search, Profile)
│   │   │   ├── HomeStack.tsx                # Home tab stack
│   │   │   ├── CameraStack.tsx              # Camera tab stack
│   │   │   ├── SearchStack.tsx              # Search tab stack
│   │   │   └── ProfileStack.tsx             # Profile tab stack
│   │   │
│   │   ├── screens/                         # Telas
│   │   │   ├── auth/
│   │   │   │   ├── LoginScreen.tsx
│   │   │   │   ├── RegisterScreen.tsx
│   │   │   │   ├── ForgotPasswordScreen.tsx
│   │   │   │   └── OnboardingScreen.tsx
│   │   │   │
│   │   │   ├── home/
│   │   │   │   ├── HomeScreen.tsx           # Resumo diário + lista de refeições
│   │   │   │   ├── MealDetailScreen.tsx     # Detalhes de uma refeição
│   │   │   │   ├── ManualMealScreen.tsx     # Registro manual de refeição
│   │   │   │   ├── HistoryScreen.tsx        # Histórico semanal/mensal
│   │   │   │   └── GlycemiaScreen.tsx       # Registro de glicemia
│   │   │   │
│   │   │   ├── camera/
│   │   │   │   ├── CameraScreen.tsx         # Captura de foto
│   │   │   │   ├── RecognitionResultScreen.tsx  # Resultado do reconhecimento
│   │   │   │   ├── AdjustItemScreen.tsx     # Ajuste de porção/correção
│   │   │   │   └── CorrectFoodScreen.tsx    # Buscar alimento correto
│   │   │   │
│   │   │   ├── search/
│   │   │   │   ├── SearchScreen.tsx         # Busca de alimentos
│   │   │   │   ├── FoodDetailScreen.tsx     # Detalhes do alimento
│   │   │   │   └── NewFoodScreen.tsx        # Cadastro de alimento
│   │   │   │
│   │   │   └── profile/
│   │   │       ├── ProfileScreen.tsx        # Perfil do usuário
│   │   │       └── EditProfileScreen.tsx    # Editar perfil
│   │   │
│   │   ├── components/                      # Componentes reutilizáveis
│   │   │   ├── common/
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   ├── Loading.tsx
│   │   │   │   ├── ErrorMessage.tsx
│   │   │   │   └── EmptyState.tsx
│   │   │   │
│   │   │   ├── food/
│   │   │   │   ├── FoodCard.tsx             # Card de alimento (busca)
│   │   │   │   ├── FoodListItem.tsx         # Item de lista de alimento
│   │   │   │   ├── CategoryGrid.tsx         # Grid de categorias
│   │   │   │   └── PortionSlider.tsx        # Slider de ajuste de porção
│   │   │   │
│   │   │   ├── meal/
│   │   │   │   ├── MealCard.tsx             # Card de refeição (home)
│   │   │   │   ├── MealItemRow.tsx          # Linha de item na refeição
│   │   │   │   ├── DailySummaryCard.tsx     # Card de resumo diário
│   │   │   │   └── CarbProgressBar.tsx      # Barra de progresso de carbs
│   │   │   │
│   │   │   └── recognition/
│   │   │       ├── RecognizedFoodCard.tsx    # Card de alimento reconhecido
│   │   │       ├── ConfidenceBadge.tsx       # Badge de confiança (%)
│   │   │       └── BoundingBoxOverlay.tsx    # Overlay de bounding boxes na foto
│   │   │
│   │   ├── services/                        # Camada de comunicação com API
│   │   │   ├── api.ts                       # Axios instance configurada
│   │   │   ├── authService.ts               # Chamadas /auth/*
│   │   │   ├── foodService.ts               # Chamadas /foods/*
│   │   │   ├── mealService.ts               # Chamadas /meals/*
│   │   │   └── recognitionService.ts        # Chamadas /recognize/*
│   │   │
│   │   ├── store/                           # Estado global (Context API ou Zustand)
│   │   │   ├── AuthContext.tsx              # Contexto de autenticação
│   │   │   ├── MealContext.tsx              # Contexto de refeições do dia
│   │   │   └── FoodCacheContext.tsx         # Contexto de cache local
│   │   │
│   │   ├── hooks/                           # Custom hooks
│   │   │   ├── useAuth.ts
│   │   │   ├── useFoods.ts
│   │   │   ├── useMeals.ts
│   │   │   └── useRecognition.ts
│   │   │
│   │   ├── database/                        # SQLite local (offline)
│   │   │   ├── database.ts                  # Inicialização SQLite
│   │   │   ├── foodsLocalDB.ts              # CRUD local de alimentos
│   │   │   └── syncService.ts               # Sincronização com backend
│   │   │
│   │   ├── types/                           # TypeScript types/interfaces
│   │   │   ├── user.ts
│   │   │   ├── food.ts
│   │   │   ├── meal.ts
│   │   │   ├── recognition.ts
│   │   │   └── api.ts
│   │   │
│   │   ├── utils/                           # Utilitários
│   │   │   ├── constants.ts                 # Constantes (API_URL, etc.)
│   │   │   ├── formatters.ts                # Formatação de datas, números
│   │   │   ├── validators.ts                # Validação de formulários
│   │   │   └── carbCalculator.ts            # Cálculos de carboidratos
│   │   │
│   │   └── theme/                           # Design system
│   │       ├── colors.ts
│   │       ├── typography.ts
│   │       ├── spacing.ts
│   │       └── index.ts
│   │
│   ├── android/                             # Código nativo Android
│   ├── ios/                                 # Código nativo iOS
│   │
│   └── __tests__/                           # Testes
│       ├── screens/
│       ├── components/
│       └── services/
│
├── docker-compose.yml                       # Orquestração: Flask + PostgreSQL + Redis
├── docker-compose.dev.yml                   # Override para desenvolvimento
├── .gitignore
├── README.md
└── Makefile                                 # Comandos úteis (make dev, make test, make seed)

Resumo da Estrutura
Diretório 	Propósito 	Tecnologia
docs/ 	Documentação completa do projeto 	Markdown + PlantUML
backend/ 	API Service RESTful 	Python, Flask, SQLAlchemy, PyTorch
backend/app/models/ 	Modelos de dados (ORM) 	SQLAlchemy
backend/app/schemas/ 	Serialização e validação 	Marshmallow
backend/app/blueprints/ 	Rotas HTTP 	Flask Blueprints
backend/app/services/ 	Lógica de negócio 	Python
backend/app/ai/ 	Pipeline de IA/ML 	PyTorch, YOLOv8
backend/seeds/ 	Dados iniciais (TACO, categorias) 	CSV, JSON
backend/tests/ 	Testes automatizados 	pytest
mobile/src/screens/ 	Telas do app 	React Native, TypeScript
mobile/src/components/ 	Componentes reutilizáveis 	React Native
mobile/src/services/ 	Comunicação com API 	Axios
mobile/src/store/ 	Estado global 	Context API / Zustand
mobile/src/database/ 	Cache offline 	SQLite