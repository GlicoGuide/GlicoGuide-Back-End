# GlicoGuide Server — Guia de Deploy (Railway)

Passo a passo para colocar o backend em produção no Railway.

---

## Pré-requisitos

- Conta no [Railway](https://railway.app)
- CLI do Railway instalada: `npm install -g @railway/cli`
- Repositório no GitHub (`Back-endglicoguide`)

---

## 1. Criar o projeto no Railway

1. Acesse [railway.app](https://railway.app) e faça login
2. Clique em **New Project**
3. Selecione **Deploy from GitHub repo**
4. Escolha o repositório `Back-endglicoguide`
5. O Railway detecta automaticamente o `Dockerfile` e configura o build

---

## 2. Adicionar o PostgreSQL

1. No painel do projeto, clique em **+ New**
2. Selecione **Database → Add PostgreSQL**
3. O Railway cria o banco e injeta automaticamente a variável `DATABASE_URL` no ambiente

---

## 3. Configurar as variáveis de ambiente

No painel do serviço Flask → aba **Variables**, adicione:

| Variável | Valor |
|---|---|
| `OPENAI_API_KEY` | Sua chave da OpenAI (`sk-...`) |
| `JWT_SECRET_KEY` | String longa e aleatória (use `openssl rand -hex 32`) |
| `DATABASE_URL` | Preenchida automaticamente pelo PostgreSQL do Railway |
| `POSTGRES_USER` | Mesmo usuário do banco |
| `POSTGRES_PASSWORD` | Mesma senha do banco |
| `POSTGRES_DB` | Nome do banco (`glicoguide`) |

> **Importante:** nunca commite o `.env` com valores reais. O `.env` serve apenas para desenvolvimento local.

---

## 4. Configurar a porta

O Railway usa a variável `PORT` para definir a porta do servidor. O `entrypoint.sh` já trata isso via Gunicorn. Se necessário, adicione a variável:

```
PORT=5001
```

---

## 5. Deploy

O Railway faz deploy automaticamente a cada `git push` na branch principal.

Para forçar um deploy manual:
```bash
railway up
```

Ou via painel: **Deployments → Trigger Deploy**

---

## 6. Obter a URL de produção

1. No painel do serviço → aba **Settings**
2. Em **Domains**, clique em **Generate Domain**
3. Você receberá uma URL no formato: `https://back-end-production-xxxx.up.railway.app`

Copie essa URL e atualize no app mobile:

```ts
// glicoguideapp/src/services/api.ts
const PROD_URL = 'https://back-end-production-xxxx.up.railway.app';
```

---

## 7. Verificar se está funcionando

```bash
# Testar endpoint público
curl https://back-end-production-xxxx.up.railway.app/

# Testar conexão com a OpenAI (requer token)
curl -H "Authorization: Bearer <token>" \
  https://back-end-production-xxxx.up.railway.app/check_openai_connection
```

---

## 8. Migrations em produção

As migrations são aplicadas automaticamente pelo `entrypoint.sh` a cada deploy. Para rodar manualmente:

```bash
railway run flask --app app db upgrade
```

---

## Checklist antes de publicar nas lojas

- [ ] `OPENAI_API_KEY` configurada no Railway
- [ ] `JWT_SECRET_KEY` configurada com valor aleatório longo
- [ ] PostgreSQL adicionado ao projeto no Railway
- [ ] Migrations aplicadas (`flask db upgrade`)
- [ ] URL de produção copiada para `PROD_URL` em `api.ts`
- [ ] Testar cadastro, login e análise de prato pelo app com a URL de produção
- [ ] `PROD_URL` no app atualizada para `https://` (nunca `http://`)

---

## Gerar JWT_SECRET_KEY segura

```bash
openssl rand -hex 32
# Ex: a3f8c2e1d4b7a9f0e2c3d5b8a1f4e7c0d2b5a8f1e3c6d9b2a5f8e0c3d6b9a2
```

---

## Custos estimados (Railway — plano Hobby)

| Recurso | Custo |
|---|---|
| Serviço Flask | ~$5/mês |
| PostgreSQL | ~$5/mês |
| **Total** | **~$10/mês** |

> Railway cobra por uso. Para apps com pouco tráfego, o custo tende a ficar abaixo disso.
