# Diário de aprendizagem

Uma entrada por sessão: data, objetivo, o que funcionou, o que quebrou (com o erro e a solução) e o próximo passo.

---

## 2026-12-03 · Sessão 1: setup do laboratório

**Objetivo:** montar a estrutura do repositório, instalar as skills (pintura e motion) e conferir toda a cadeia de ferramentas antes de pintar qualquer coisa.

**Ambiente:** container Linux na nuvem (sessão do Claude Code), 4 CPUs, 15 GB de RAM. Python 3.13 · numpy 2.5.3 · Pillow 13.0.0 · Node 22.23.5 · FFmpeg 6.1.1 · Chromium/Playwright pré-instalados.

### O que funcionou
- **claude-drawing-skill**: `git clone` em `.claude/skills/claude-drawing`, como o README pede. Dependências (numpy, Pillow) já estavam.
- **motion-graphics-skills**: `npx skills add charlie947/motion-graphics-skills -a claude-code -y` instalou 15 skills em `.claude/skills/` e gerou `skills-lock.json` com o commit de cada uma.
- **HyperFrames**: `npx skills add heygen-com/hyperframes` trouxe 9 skills (a principal é `hyperframes-cli`). A CLI 0.10.10 rodou, e o `doctor` achou Chrome, FFmpeg e FFprobe. Os itens opcionais que faltam (whisper-cpp, Kokoro, MusicGen, Docker) não são usados aqui.
- **Plano B de export** testado: uma página com `window.seek(t)` capturada quadro a quadro pelo Playwright (30 PNGs) e codificada pelo ffmpeg em H.264. Funcionou de primeira.
- **Skills fora do git**: decidi não versionar `.claude/skills/` e sim o `skills-lock.json` mais o `tools/install_skills.sh` (ver [ADR 0001](decisoes/0001-skills-fora-do-git.md)). `npx skills install --dry-run` confirmou que o lock restaura todas as skills no commit certo.

### O que quebrou
- **edge-tts não sai deste container.**
  1. Primeira tentativa: `ClientConnectorDNSError: Cannot connect to host speech.platform.bing.com:443`. O aiohttp (usado pelo edge-tts) não lê `HTTPS_PROXY` sozinho, então tentou resolver o DNS direto.
  2. Com `--proxy http://127.0.0.1:41971`: `403 Forbidden (agent proxy: no rule or network setting allows this host)`. A política de rede do ambiente não libera `speech.platform.bing.com`.
  3. Mesmo liberando o host, o edge-tts fala com o serviço por **WebSocket**, e o proxy deste ambiente não suporta upgrade de WebSocket.
  - **Aprendizado:** TTS "grátis e online" depende de rede. Em CI ou num container fechado, ele é o elo mais frágil do pipeline. A voz só entra na etapa 5; até lá preciso escolher entre gerar a narração na minha máquina e trazer só os `.json` de tempos para o repo, ou liberar a rede do ambiente.
- **Licença:** o HyperFrames é Apache-2.0, não MIT como eu tinha anotado. Corrigido em `docs/creditos.md`.

### Detalhes do artigo que já apareceram na leitura
- O texto (p. 5) diz "LS (… Beta = 0.59)" sem o sinal; a Figura 1 e a Tabela 2 trazem −0,59. Fica −0,59 (registrado em `fatos.md`).
- O PeNSE aparece como **15,55%** no artigo (p. 3), não 15,5%. Pela regra de "nunca arredondar", vai 15,55% na tela.
- Na Tabela 2 (p. 7), as linhas do Modelo 2 repetem o rótulo "Depression Symptoms", mas o bloco é de saúde mental. Erro de diagramação do artigo; os valores batem com a Figura 3.

### Próximo passo
Look-dev: pintar a Bia (pose "cansada", sentada na carteira) em GrainBook e BlueBook, 2 a 4 rodadas cada, e salvar v1/v2 para `docs/estilos.md`.
