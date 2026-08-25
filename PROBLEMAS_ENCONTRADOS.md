# Problemas Encontrados — Auditoria GlicoGuide Backend (2026-08-25)

> Levantamento feito antes de iniciar o trabalho descrito em `spec.md`. Cada item abaixo foi confirmado por diagnóstico real (rodando código/testes), não só por leitura estática, exceto onde marcado.

## 🔴 Crítico — segurança/saúde

### 1. Parâmetros clínicos de cálculo de insulina sem validação nenhuma

`blueprints/insulin.py`, rota `POST /api/insulin/calcular`: `ratio_carb` e `fator_correcao` — os dois parâmetros que definem a dose de insulina calculada — vêm direto do corpo da requisição HTTP, sem nenhuma checagem de faixa:

```python
ratio_carb = float(request.form.get('ratio_carb', 15))
fator_correcao = float(request.form.get('fator_correcao', 40))
```

Qualquer cliente (app com bug, requisição manual, ou entrada maliciosa) pode enviar valores fora de qualquer faixa clínica plausível, e o sistema calcula e devolve a dose normalmente. Combinado com a ausência de validação na estimativa de carboidratos da IA e na dose final, **hoje não existe nenhuma barreira de segurança em todo o fluxo de cálculo de insulina**.

**✅ Corrigido nesta rodada** (Tarefa 2 de `spec.md`): `services/insulin_service.py` ganhou `validar_parametros_clinicos` (rejeita `ratio_carb`/`fator_correcao` fora de faixa com HTTP 400) e `avaliar_confiabilidade` (sinaliza `confianca_baixa`/`requer_confirmacao` quando o carboidrato estimado ou a dose final saem do plausível). O app (`AnaliseDePratoScreen.tsx`) agora esconde os valores calculados atrás de uma confirmação explícita do usuário quando alguma dessas flags vem `true`. **Continua pendente**: `ratio_carb`/`fator_correcao` ainda vêm do corpo da requisição a cada chamada, em vez de um perfil clínico por paciente configurado por um profissional de saúde — os limites atuais são uma barreira genérica, não uma personalização real. Ver "Próximos passos" em `spec.md`.

---

## 🟠 Bloqueador — impede o sistema de rodar

### 2. `.env.example` não existia no repositório — e o `.gitignore` também o bloqueava

O `README.md` instrui `cp .env.example .env`, mas o arquivo não existia (removido/nunca recriado no commit `a0bd9a5 security: remove .env from tracking and fix .gitignore`). Além disso, o próprio `.gitignore` tinha uma regra `.env.example` explícita — ou seja, mesmo que alguém criasse o arquivo, o git ignoraria ele silenciosamente, e o problema voltaria na próxima pessoa que clonasse o repo. Sem isso, ninguém sabe quais variáveis preencher sem ler o texto do README manualmente, e a aplicação crasha na inicialização sem elas.

**✅ Corrigido nesta rodada**: `.env.example` criado na raiz de `GlicoGuide-Back-End/`, e `.gitignore` ajustado (`!.env.example` após a regra `.env.*`) para garantir que ele seja versionado.

### 3. Migration quebra em SQLite

`migrations/versions/af8d7394b867_adicionar_senha_ao_usuario.py` usa `batch_op.create_unique_constraint(None, ['email'])` — constraint sem nome. Funciona em Postgres, mas quebra em SQLite (`ValueError: Constraint must have a name`) porque o modo batch do Alembic precisa recriar a tabela inteira e exige nome de constraint. O comentário original no arquivo já sinalizava isso ("please adjust!") e nunca foi ajustado. Nunca foi pego pelo CI porque os testes usam `db.create_all()`, não `flask db upgrade`.

**✅ Corrigido nesta rodada**: constraint nomeada (`uq_users_email`) no `upgrade()` e no `downgrade()`. Confirmado rodando `flask db upgrade` do zero em SQLite — todas as 9 migrations (incluindo a nova da Tarefa 3) aplicam sem erro.

---

## 🟡 Inconsistência de documentação

### 4. `DEPLOY.md` descreve um `entrypoint.sh` que não existe

O `DEPLOY.md` afirma que o `entrypoint.sh` já trata a variável `PORT` do Railway via Gunicorn. Na realidade, o `entrypoint.sh` atual roda o servidor de desenvolvimento do Flask (`flask --app app run --host=0.0.0.0 --port=5001`), com porta fixa, sem Gunicorn e sem ler `PORT`. Não há Gunicorn nem no `entrypoint.sh` nem no `requirements.txt`.

Isso bloquearia qualquer deploy real em produção — o container não respeitaria a porta dinâmica que o Railway atribui, e o servidor de dev do Flask não é apropriado pra produção (sem worker pool, sem robustez a carga).

**✅ Corrigido nesta rodada**: `gunicorn==23.0.0` adicionado ao `requirements.txt`; `entrypoint.sh` agora roda `gunicorn --bind "0.0.0.0:${PORT:-5001}" app:app`. Testado localmente com `PORT` customizada — responde corretamente. O texto do `DEPLOY.md` já descrevia esse comportamento (só o código é que não batia); agora bate, não precisou editar o `DEPLOY.md`.

### 5. `README.md` pede Python 3.13; ambiente de diagnóstico só tinha 3.14 disponível

Não causou nenhum problema real durante o diagnóstico (tudo instalou e rodou normalmente em 3.14), mas vale confirmar compatibilidade explícita ou fixar a versão via `.python-version`/`pyproject.toml` se for importante manter 3.13 especificamente.

---

## 🟢 Menor — limpeza

### 6. Código morto em `services/image_service.py`

Função `save_image` para persistir imagem em disco, não usada em lugar nenhum do código atual (a aplicação envia a imagem direto para a OpenAI em base64, sem persistir — inclusive por razões de LGPD, evitar reter fotos de saúde). O próprio comentário no arquivo já indicava que era sobra de um teste antigo.

**✅ Corrigido nesta rodada**: arquivo removido (confirmado sem nenhuma referência em todo o backend antes de apagar), e as menções a ele em `README.md` e `docs/glicoguide estrutura.md` atualizadas.

### 7. Ausência de teste fim a fim para `POST /api/insulin/calcular`

`tests/test_insulin_service.py` testava `calcular_bolus` isoladamente, mas não existia teste que exercitasse a rota completa (que dependeria de mock da chamada à OpenAI).

**✅ Corrigido nesta rodada**: `tests/test_insulin_route.py` cobre a rota inteira com `analyze_meal_image` mockado — faixa normal, carboidrato implausível, dose acima do teto, parâmetros clínicos inválidos (400) e autenticação obrigatória.

### 8. Sem cobertura de teste de UI/E2E para o fluxo de análise de imagem

Confirmado no próprio roadmap do `PROJETO.md` (frontend): "Testes de UI/E2E — a cobertura atual é unitária (Jest/pytest); não há Detox/Maestro ainda". Relevante porque a Tarefa 2 de `spec.md` incluiu mudança de comportamento na tela `AnaliseDePratoScreen.tsx` (exigir confirmação quando `confianca_baixa`/`requer_confirmacao`).

**🟡 Parcialmente endereçado nesta rodada**: adicionado `@testing-library/react-native` (dev dependency) e `src/screens/__tests__/AnaliseDePratoScreen.test.tsx`, cobrindo com interação real (tocar em botões, digitar, aguardar re-render) os três cenários da Tarefa 2 — resultado confiável mostra a dose direto, `confianca_baixa` esconde os valores até confirmação, `requer_confirmacao` idem. **Isso não é Detox/Maestro** (não roda no simulador/dispositivo real, não cobre navegação entre telas nem permissões de câmera de verdade) — é um teste de componente isolado, rodando no Jest normal (`npm test`). Ainda vale considerar Detox/Maestro de verdade como próximo passo se o app crescer.

**Nota técnica**: `@testing-library/react-native@14` (a versão atual, mantida) tornou `render()` assíncrono nesta stack (React 19 + RN 0.84) e gerou "overlapping act() calls" nos testes — fixado usando a `v12.9.0` (não mantida ativamente, mas com API síncrona previsível). Se o projeto migrar pra v13/v14 no futuro, os testes precisam ser ajustados para `await render(...)`.
