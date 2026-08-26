# Estado do ambiente de desenvolvimento (2026-08-26)

> Anotação de continuidade: o que foi validado nesta máquina, para retomar em outra sessão/PC sem redescobrir tudo do zero. Complementa `spec.md` e `PROBLEMAS_ENCONTRADOS.md`.

## Backend (`GlicoGuide-Back-End/`)

- `docker compose` (plugin v2) **não está instalado** nesta máquina — só o binário `docker` standalone. `docker-compose.yml` do repo não roda direto até instalar o plugin.
- Caminho que funciona hoje sem Docker: rodar local com SQLite.
  1. Existe um `.venv` compartilhado em `/home/souza/Develop/glicoguide/.venv`, gerenciado por **`uv`** — **não tem `pip`** dentro dele. Instalar dependências com:
     ```bash
     uv pip install --python /home/souza/Develop/glicoguide/.venv/bin/python -r requirements-dev.txt -r requirements.txt
     ```
  2. `.env` local (não versionado) com:
     ```
     DATABASE_URL=sqlite:///dev.db
     JWT_SECRET_KEY=<qualquer coisa longa para dev>
     OPENAI_API_KEY=<precisa ser real só para exercitar análise de imagem/chat>
     ```
  3. `flask db upgrade` — todas as 9 migrations aplicam sem erro em SQLite.
  4. `flask --app app run --host=0.0.0.0 --port=5001` — confirmado respondendo `200` em `GET /info`.
- `pytest -v`: **41/41 passando** nesta máquina.
- **Nunca validado nesta máquina**: migrations contra Postgres real, chamada real à API da OpenAI (testes usam mock), deploy no Railway.

## App Android (`GlicoGuide-Front-End/`)

React Native 0.84.1 (bare, não Expo) + React 19.2.3.

- Ambiente Android **já está pronto** nesta máquina, nada precisou ser instalado:
  - SDK em `/home/souza/Android/Sdk`: platform 36 + build-tools 36.0.0 + NDK 27.1.12297006 — bate exatamente com `android/build.gradle` (compileSdk/targetSdk 36).
  - `android/local.properties` já aponta pro SDK certo.
  - `java` do sistema é JDK 25 (não compatível com o Gradle/AGP desta versão do RN), **mas** `~/.gradle/gradle.properties` já tem `org.gradle.java.home` apontando para uma JDK 17 instalada (`~/.jdks/jdk-17.0.20.1+1`) — é essa que o Gradle usa de fato. Isso é o motivo do build funcionar mesmo com JDK 25 como padrão do sistema.
  - `adb` existe em `$ANDROID_HOME/platform-tools/adb`, só não está no `PATH` do shell por padrão.
- **Build de verdade testado**: `./android/gradlew -p android assembleDebug` → `BUILD SUCCESSFUL`, gerou `android/app/build/outputs/apk/debug/app-debug.apk`.
- **Falta para rodar (não só compilar)**: nenhum emulador criado (`~/.android/avd` vazio) e nenhum device físico conectado (`adb devices` retorna lista vazia). Para rodar de fato: criar um AVD (Android Studio → Device Manager) **ou** plugar um celular com depuração USB ativada, depois `npm run android`.

## Próximo passo natural

Ver seção "Próximos passos" em `spec.md` — o item mais direto para continuar é a implementação completa do fluxo médico-paciente (API + telas), já que o schema de banco foi preparado na Tarefa 3.
