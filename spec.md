# GlicoGuide Backend — Spec de Trabalho

> Documento de handoff. Público: o dono do projeto e uma LLM que pode continuar a implementação de forma autônoma. Sempre que um passo depender de acesso que só o dono do projeto tem (ex: conta Railway), isso está marcado explicitamente como **[MANUAL — só o dono do projeto]**.

## Contexto

O backend (`GlicoGuide-Back-End`, Flask + SQLAlchemy + Postgres) parou de funcionar depois de uma alteração de um colega. Uma auditoria da base de código (2026-08-25) mostrou que a lógica de negócio está saudável (21/21 testes passam), mas o **bootstrapping** está quebrado, e existe um problema de segurança real no fluxo de cálculo de dose de insulina. Além disso, há uma funcionalidade nova (vínculo médico-paciente) que precisa de preparação estrutural, sem ainda ser implementada por completo.

Este documento cobre três frentes de trabalho, nesta ordem de prioridade:

1. **Consertar o bootstrap** — o backend precisa voltar a rodar localmente.
2. **Redundância anti-alucinação** — proteger o cálculo de dose de insulina contra estimativa errada da IA (GPT-4o) ou parâmetros inválidos.
3. **Preparação de schema para médico-paciente** — só a migration de banco, sem API nem UI ainda.

Deploy real em produção (Railway) e a implementação completa do fluxo médico-paciente (API + telas) ficam **fora do escopo desta rodada**, documentados na seção "Próximos passos" no fim.

---

## Tarefa 1 — Consertar o bootstrap

### Causa raiz (confirmada por diagnóstico real, não só leitura de código)

O código da aplicação está saudável. O problema é 100% de bootstrapping:

1. **`.env.example` não existe no repositório.** O commit `a0bd9a5 security: remove .env from tracking and fix .gitignore` removeu o `.env` real do versionamento (correto), mas nunca criou o `.env.example` substituto. O `README.md` instrui `cp .env.example .env`, e esse passo falha porque o arquivo não existe. Sem as variáveis de ambiente, a aplicação crasha na inicialização:
   ```
   RuntimeError: Either 'SQLALCHEMY_DATABASE_URI' or 'SQLALCHEMY_BINDS' must be set.
   ```
2. **A migration `migrations/versions/af8d7394b867_adicionar_senha_ao_usuario.py` quebra em SQLite.** Ela usa `batch_op.create_unique_constraint(None, ['email'])` — constraint sem nome. Isso é aceito em Postgres, mas o modo batch do Alembic em SQLite precisa recriar a tabela inteira e exige nome de constraint:
   ```
   ValueError: Constraint must have a name
   ```
   Isso nunca foi pego pelo CI porque os testes usam `db.create_all()` (SQLite em memória), nunca rodam `flask db upgrade` de verdade.

### O que fazer

1. Criar `.env.example` na raiz de `GlicoGuide-Back-End/`, com todas as variáveis já documentadas em texto no `README.md`:
   ```
   OPENAI_API_KEY=
   DATABASE_URL=postgresql://user:password@localhost:5432/glicoguide
   JWT_SECRET_KEY=
   POSTGRES_USER=
   POSTGRES_PASSWORD=
   POSTGRES_DB=
   ```
   Preencher com valores de exemplo/placeholder óbvios (nunca uma chave real).

2. Corrigir a migration nomeando a constraint:
   ```python
   with op.batch_alter_table('users', schema=None) as batch_op:
       batch_op.create_unique_constraint('uq_users_email', ['email'])
   ```
   Rodar `flask db upgrade` contra SQLite local para confirmar que aplica sem erro, além de contra Postgres (ambiente real).

3. Confirmar que o fluxo completo local funciona, do zero:
   ```bash
   cd GlicoGuide-Back-End
   cp .env.example .env   # preencher com valores reais de dev
   docker compose up --build
   ```
   ou, sem Docker:
   ```bash
   python -m venv venv && source venv/bin/activate
   pip install -r requirements-dev.txt
   export $(cat .env | xargs)   # ou equivalente
   flask db upgrade
   flask run
   curl http://localhost:5001/info   # deve responder 200
   ```

### Critério de aceite

- `pytest -v` continua passando 100%.
- `flask db upgrade` roda sem erro tanto contra SQLite quanto Postgres.
- Um clone limpo do repositório, seguindo o `README.md` do zero (`cp .env.example .env` → preencher → `docker compose up`), sobe sem nenhum erro.
- `.env.example` versionado no git; `.env` real continua no `.gitignore`.

---

## Tarefa 2 — Redundância anti-alucinação no cálculo de insulina

### Problema atual (achado de segurança, não só de qualidade)

Rota `POST /api/insulin/calcular` (`blueprints/insulin.py`):

1. A estimativa de carboidratos vem do GPT-4o (`services/openai_service.py::analyze_meal_image`) — um modelo generativo, sujeito a alucinação, sem nenhuma checagem de sanidade sobre o valor retornado.
2. Os parâmetros clínicos `ratio_carb` e `fator_correcao` (que definem a dose calculada) **vêm direto do corpo da requisição HTTP**, sem validação de faixa nenhuma:
   ```python
   ratio_carb = float(request.form.get('ratio_carb', 15))
   fator_correcao = float(request.form.get('fator_correcao', 40))
   ```
   Qualquer cliente pode enviar valores fora de qualquer faixa plausível e o sistema aceita.
3. `services/insulin_service.py::calcular_bolus` faz o cálculo puro, sem nenhum teto ou faixa aplicada ao resultado — só garante que não seja negativo.

Ou seja: hoje não existe nenhuma barreira em nenhum dos três pontos (estimativa da IA, parâmetros clínicos, dose final). Um erro em qualquer um dos três — alucinação da IA, bug de digitação no app, ou valor malicioso — chega direto na tela do usuário como se fosse confiável.

### Referência clínica de literatura (ponto de partida — ⚠️ ver ressalva abaixo)

Pesquisa em diretrizes ADA/ISPAD e configurações padrão de dispositivos comerciais (bombas de insulina, apps liberados pela FDA como InPen, Accu-Chek Bolus Advisor):

| Parâmetro | Faixa de referência |
|---|---|
| ICR — razão insulina:carboidrato (`ratio_carb`) | 1 U : 5–15 g (DM1 adulto); 1 U : 10–25 g (DM2 insulinizado) |
| ISF — fator de correção (`fator_correcao`) | 30–50 mg/dL por unidade (faixa comum); 15–100 mg/dL/U em extremos individuais |
| Teto de bolus único (`bolus_total_u`) | Dispositivos comerciais usam tetos configuráveis tipicamente entre 10–25 U, nunca um número clínico fixo universal |
| Total de carboidratos por refeição (`total_carboidratos_g`, saída da IA) | Sem norma formal — usar bom senso de porção de prato: acima de ~200g em uma única refeição é incomum e deveria gerar alerta |

**⚠️ Ressalva obrigatória, para deixar explícita no comportamento do sistema**: nenhuma fonte consultada (ADA, ISPAD, fabricantes de bomba, apps FDA-cleared) endossa um sistema automatizado definindo esses parâmetros sem supervisão clínica — eles são sempre configurados por um profissional de saúde, por paciente. Os números acima são um **ponto de partida conservador para o guardrail técnico**, não uma prescrição. O sistema deve deixar isso visível ao usuário (ex: texto "faixas de referência, não substituem orientação médica" — o app já tem esse tipo de disclaimer em `LegalModal.tsx`, reaproveitar o padrão).

### O que fazer

Implementar validação determinística em código (sem chamada a LLM adicional) nos três pontos, seguindo o padrão da indústria **"teto + alerta/confirmação obrigatória"**, nunca bloqueio silencioso nem aceitação automática:

1. **Validar `ratio_carb` e `fator_correcao` recebidos no request** contra as faixas da tabela acima. Fora da faixa → rejeitar com HTTP 400 e mensagem clara (esses são parâmetros que deveriam vir de um perfil clínico do paciente no futuro, não de um campo de formulário livre — registrar isso como nota de melhoria futura).
2. **Validar `total_carboidratos_g`** retornado pela IA contra uma faixa plausível (0–250g por refeição). Fora da faixa → não descartar silenciosamente: a refeição continua sendo salva (histórico não se perde), mas a resposta traz `"confianca_baixa": true` e os pontos de gamificação não são creditados automaticamente.
3. **Validar `bolus_total_u`** final contra um teto configurável (15U, sinalizado como ajustável). Acima do teto → resposta HTTP 200 normal, mas com `"requer_confirmacao": true`, e pontos também não são creditados automaticamente.
4. **No frontend** (`AnaliseDePratoScreen.tsx`): quando a resposta trouxer `confianca_baixa` ou `requer_confirmacao`, exibir aviso visual e exigir toque explícito do usuário confirmando "usar mesmo assim" antes de qualquer ação subsequente (crédito de pontos, salvar como referência). Nunca aplicar a dose automaticamente.

### Fora de escopo nesta rodada

Segunda opinião via visão computacional real (ex: API Calorie Mama — identificada como opção mais rápida de integrar: uma chamada REST, já devolve alimento + porção + carboidratos). Fica documentada como próxima fase, a ser prototipada numa versão separada/de teste antes de entrar em produção — **não implementar agora**.

### Critério de aceite

- Enviar `ratio_carb=999` (ou qualquer valor fora da faixa) para `POST /api/insulin/calcular` retorna 400.
- Um teste (mock da resposta da OpenAI) simulando `total_carboidratos_g` absurdo (ex: 5000g) faz a resposta trazer `confianca_baixa: true`.
- Um teste simulando uma combinação de parâmetros que gere `bolus_total_u` acima do teto faz a resposta trazer `requer_confirmacao: true`.
- Testes novos em `tests/test_insulin_service.py` ou um novo `tests/test_insulin_guardrails.py` cobrindo os três casos acima.
- Nenhum teste existente quebra.

---

## Tarefa 3 — Preparação de schema para médico-paciente (só migration)

**Escopo desta rodada: apenas a estrutura de banco de dados, via migration. Nenhuma rota de API nova, nenhuma tela nova, nenhum fluxo funcionando.** O objetivo é não precisar de uma migration destrutiva quando a feature completa for implementada depois.

### Estado atual

Não existe hoje nenhuma distinção de tipo de usuário, nenhum model `Medico`/`Doctor`, nenhuma FK entre usuários. `blueprints/medico.py` (`GET /api/medico/resumo`) é só um resumo clínico que o próprio usuário vê sobre si mesmo — não tem relação com um médico acessando outro cadastro.

### O que fazer

1. Adicionar ao model `User` (`models/user.py`) um campo de tipo de usuário:
   ```python
   tipo_usuario = db.Column(db.String(20), nullable=False, server_default='paciente')
   # valores esperados (nível de aplicação, não constraint de banco ainda): 'paciente' | 'medico'
   ```
   Migration deve aplicar `server_default='paciente'` para não quebrar linhas existentes.

2. Criar tabela nova de vínculo (sem endpoint/UI usando ela ainda):
   ```python
   class VinculoMedicoPaciente(db.Model):
       __tablename__ = 'vinculos_medico_paciente'

       id = db.Column(db.Integer, primary_key=True)
       paciente_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
       # unique=True garante 1 médico por paciente
       medico_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
       status = db.Column(db.String(20), nullable=False, default='pendente')
       # 'pendente' | 'aprovado' | 'revogado'
       invite_token = db.Column(db.String(64), unique=True, nullable=True)
       created_at = db.Column(db.DateTime, default=datetime.utcnow)
       approved_at = db.Column(db.DateTime, nullable=True)
   ```
3. Gerar e aplicar a migration Alembic correspondente (`flask db migrate -m "prep schema medico-paciente"` + revisão manual do arquivo gerado, seguindo o mesmo cuidado da Tarefa 1 com nomes de constraint para compatibilidade com SQLite).
4. Não criar blueprint, não criar rota, não alterar nenhuma tela do app nesta rodada.

### Critério de aceite

- Migration nova em `migrations/versions/`, aplica sem erro em SQLite e Postgres.
- `pytest -v` continua passando 100% (nenhum teste depende dessas tabelas ainda).
- Nenhuma rota nova, nenhum blueprint novo, nenhuma tela nova.

### Design completo da feature (documentado para implementação futura, fora desta rodada)

Quando for implementada de verdade:

- **Vínculo**: médico gera um link de convite (`invite_token`); paciente abre o link no app e aprova explicitamente — vínculo nunca é automático (exigência de consentimento, dado que o app já leva LGPD a sério — ver `LGPD.md`).
- **Cardinalidade**: 1 médico por paciente; 1 médico pode ver vários pacientes.
- **Acesso do médico**: somente leitura — histórico de refeições, registros de glicemia, cálculos de bolus/insulina. Sem escrita/edição.
- **Onde é usado**: inicialmente no mesmo app mobile, com uma visão diferente pro usuário tipo `medico` (lista de pacientes vinculados → detalhe). Um portal web separado é fase ainda mais posterior.
- **Criação de conta de médico**: via um admin, futuramente pelo portal web — nesta fase intermediária (antes do portal existir), pode ser via script/comando de backend rodado manualmente, promovendo um `User` existente a `tipo_usuario='medico'`.
- **CRM/verificação de credencial**: adiado para quando o portal web existir (campo no formulário do admin) — não é necessário na fase de script manual, já que o processo de promoção manual já é o ponto de confiança.
- **Hospitais**: mencionados como stakeholder futuro (acesso institucional, não só médico individual) — **não influencia o desenho de dados desta rodada**. Fica como nota de roadmap distante; vai exigir um novo desenho (nível de organização acima do médico) quando for priorizado.

---

## Próximos passos (fora do escopo desta rodada)

1. **Deploy real em produção (Railway)** — **[MANUAL — só o dono do projeto]**. O `DEPLOY.md` já documenta o passo a passo, mas exige login na conta Railway do dono do projeto, criação de projeto, addon Postgres, variáveis de ambiente no painel e geração de domínio — nenhum agente consegue fazer isso sem acesso à conta. **Antes de fazer esse deploy**, ver o achado sobre Gunicorn/PORT no documento de problemas encontrados — o `entrypoint.sh` atual não está pronto para produção real como o `DEPLOY.md` afirma.
2. Implementação completa do fluxo médico-paciente (API + telas), usando o schema preparado na Tarefa 3.
3. Avaliação de visão computacional real (ex: Calorie Mama) como segunda opinião no cálculo de carboidratos.
4. Perfil clínico por paciente para `ratio_carb`/`fator_correcao` (hoje aceitos por request; idealmente configurados por um profissional de saúde e armazenados por usuário).

---

## Como rodar / testar (referência rápida)

```bash
cd GlicoGuide-Back-End
python -m venv venv && source venv/bin/activate
pip install -r requirements-dev.txt
pytest -v                          # suíte completa deve passar 100%
flask db upgrade                   # aplica migrations (SQLite e Postgres)
docker compose up --build          # sobe app + Postgres localmente
curl http://localhost:5001/info    # smoke test
```
