# Uso de IA

## 11/12/2026 — Validação em ambiente limpo (issue #9)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Clonar a `main` numa pasta temporária, criar um ambiente virtual novo e seguir o README passo a passo, incluindo casos de falha; diagnosticar por que a demonstração simulada não reconheceu o C01 quando a entrada vinha por pipe (codificação `cp1252` do Python no Windows); corrigir o README (`CRITICAL` em `LOG_NIVEL`, o ambiente virtual opcional, a promessa não verificada sobre os Logs da Devel e a limitação da entrada redirecionada).
- **Sugestões descartadas** — A primeira correção que escrevi para a entrada redirecionada prometia que `PYTHONUTF8=1` resolvia. Repeti o passo, vi que no pipe do PowerShell 5.1 não resolvia, e reescrevi o texto dizendo só o que foi verificado.
- **Verificação** — 68 testes no ambiente limpo; a demonstração simulada foi executada pelo aluno, colando o C01 no terminal. Não houve outra máquina nem outra pessoa. A revisão final do aluno está pendente.

## 10/12/2026 — Revisão automática dos PRs (Graphify)

- **Ferramenta e modelo** — Graphify, aplicativo do GitHub que revisa cada PR sozinho e comenta no código. Os comentários não informam o modelo usado.
- **Tarefa e resultado aproveitado** — O aluno tratou o Graphify como um revisor sênior: leu cada comentário, decidiu se procedia e pediu a correção. No PR 23 foram três apontamentos (`LOG_NIVEL=CRITICAL` trocado por `WARNING`, saída de erro não ligada quando o logger já tinha outro manipulador e contagem repetida de trechos de apoio). No PR dos ajustes vieram três novos, que decorriam da primeira correção (linha duplicada com um manipulador simples já no `stderr`, manipulador preso ao `stderr` da primeira chamada e arquivo aberto por um teste). Todos procederam e foram corrigidos.
- **Sugestões descartadas e limites** — O relatório de verificação formal marcou `consultar_ollama` como "não verificada", porque a função de rede nunca executou nas entradas amostradas. O aluno não tratou isso como defeito nem como prova: o relatório se declara assessor, e a confiança vem dos testes e das chamadas reais ao modelo. O PR 23 foi mesclado antes de os comentários serem lidos, e por isso as correções foram em um PR separado.
- **Verificação** — Cada apontamento foi reproduzido por um teste que falhou antes da correção, e a suíte passou a ter 68 testes. A reavaliação do último commit pelo Graphify ainda estava pendente quando este registro foi escrito.

## 10/12/2026 — Parâmetros configuráveis e registros seguros (issue #8)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Ler os critérios do Avançado no Moodle; confirmar na documentação do Ollama as opções `temperature` e `num_predict`; escrever os testes primeiro e implementar `OLLAMA_TIMEOUT`, `OLLAMA_TEMPERATURA`, `OLLAMA_MAX_TOKENS`, `LOG_NIVEL` e os registros; atualizar README e `.env.example`.
- **Verificação** — 68 testes automatizados, vistos falhar antes da implementação (cinco deles após a revisão automática dos PRs, cujos apontamentos procediam e foram corrigidos; um deles, sobre fechar o arquivo aberto por um teste, foi só de limpeza); execução local do `main.py` contra um servidor falso, com conferência de que o token e o enunciado não aparecem nos registros. Um erro do assistente foi corrigido na hora: um manipulador de log do teste vazava para a saída. A revisão final do aluno está pendente.

## 09/12/2026 — Consolidação da documentação do Intermediário (issue #7)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5) com Claude in Chrome.
- **Tarefa e resultado aproveitado** — Ler a página oficial do Intermediário no Moodle e compará-la com o projeto; atualizar o README (estado atual, estrutura do código, tabela de real e simulado, limitações); criar `EXEMPLO_REAL_TERMINAL.md` a partir da saída colada pelo aluno e as notas da release `p0-intermediario`.
- **Verificação** — 51 testes executados; a leitura do Moodle foi feita com o login do próprio aluno; cada afirmação dos documentos foi conferida contra o código e os testes. A revisão final do aluno está pendente.

## 02 e 09/12/2026 — Túnel com Cloudflare e chamada real pelo terminal (issue #4)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Ajudar na configuração do Cloudflare Tunnel: adaptar o Dockerfile e o passo a passo do tutorial do fórum para `infra/tunel_devel/`, diagnosticar o 404 do nginx pelo cabeçalho `Host` e criar `OLLAMA_NOME_SERVIDOR` em `ollama_cliente.py`, com testes. Não foi aproveitado o script do tutorial que entra no portal com a senha do aluno; o endereço do túnel é copiado dos logs.
- **Verificação** — 51 testes automatizados; `curl` pelo túnel com os dois valores de `Host`; execução real do `main.py` com o C01, feita e conferida pelo aluno. A revisão final do aluno está pendente.

## Lapidação do prompt com testes no modelo (síntese)

Entre 25 e 30/11/2026, a ferramenta ajudou a lapidar o prompt e a conferência dos trechos, e cada mudança foi testada no modelo institucional na Devel (v3 a v7). Os detalhes, inclusive as sugestões descartadas, estão nas entradas de 25/11, 26/11 e 30/11 abaixo e em [Evolução](EVOLUCAO.md) e [Avaliação](AVALIACAO.md).

## 30/11/2026 — Teste da página na v7

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5) com Claude in Chrome.
- **Tarefa e resultado aproveitado** — Executar C01, C05 e C06, conferir a organização da página, registrar o observado e tirar o destaque de alerta da instrução inicial.
- **Verificação** — Respostas reais na Devel e teste local da mudança posterior. A revisão do aluno está pendente.

## 30/11/2026 — Lacunas da conferência e página organizada

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Corrigir citação em várias linhas e aviso indevido; criar `apresentacao.py`, o estilo da página e testes.
- **Verificação** — Testes antes e depois, conferência de que as saídas guardadas não perdem texto e visualização local da página. Sem teste na Devel; a revisão do aluno está pendente.

## 30/11/2026 — Avaliação da v6 na Devel

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5) com Claude in Chrome.
- **Tarefa e resultado aproveitado** — Enviar dez vezes os casos fictícios, preservar as saídas em `SAIDAS_V6.md` e comparar com o gabarito. As regras novas do prompt, sugeridas pela ferramenta, pioraram parte dos resultados.
- **Verificação** — Respostas reais; a comparação ainda precisa da revisão do aluno.

## 30/11/2026 — Conferência de trechos e prompt (issue #6)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Testes para aspas sem par, rótulo vazio e linha só com citação; correção em `analise.py`; ajustes no prompt sobre condições, participantes e prazo.
- **Verificação** — Testes antes e depois; repetição da conferência sobre as saídas guardadas da v4. O prompt novo foi testado depois, na v6, e descartado pelo aluno por piorar parte dos resultados. A revisão do aluno está pendente.

## 30/11/2026 — Avaliação de uma execução real da v5

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Comparar com o enunciado a resposta que o aluno obteve na Devel e registrar acertos e falhas, sem publicar o texto.
- **Verificação** — Presença de sete trechos e a falha das aspas sem fechar conferidas por execução local. A comparação ainda precisa da revisão do aluno.

## 30/11/2026 — Testes e tratamento de falhas (issue #5)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Escrever os testes em `tests/`, criar `configuracao.py`, tratar as falhas de comunicação, credencial e resposta e propor a variável opcional `OLLAMA_TOKEN`. Também redigir as notas da release `p0-basico`.
- **Verificação** — Testes executados antes (falhando) e depois (passando) da correção, com falhas simuladas; regressão local do terminal e da página. Sem teste com LLM real e sem construção da nova imagem Docker. A revisão do aluno está pendente.

## 26/11/2026 — Avaliação da v4 na Devel

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5) com Claude in Chrome.
- **Tarefa e resultado aproveitado** — Enviar à página os casos fictícios (duas repetições do C01 e C02 a C06), preservar as saídas em `SAIDAS_V4.md` e comparar com o gabarito.
- **Verificação** — Respostas reais da Devel. A comparação com o gabarito foi feita pela ferramenta e ainda precisa da revisão do aluno.

## 25/11/2026 — Revisão do prompt após o eco da instrução (v4)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Separar, no prompt, os títulos de seção das regras de preenchimento, depois que o modelo copiou a instrução no Objetivo.
- **Verificação** — Testes locais do terminal, da página e da conferência. A causa do eco é uma hipótese; o efeito da mudança ainda não foi observado no modelo.

## 25/11/2026 — Correção da conferência após o teste da v3

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa e resultado aproveitado** — Analisar a captura da v3 e corrigir a conferência, que ignorava o “Trecho de apoio:” no meio da linha. A conferência por início de linha, sugerida antes pela própria ferramenta, foi substituída.
- **Verificação** — Defeito reproduzido localmente antes da mudança; testes novos e anteriores passaram depois. Um caso de teste esperava um resultado que o código não pode garantir em texto sem aspas e foi ajustado, com o limite registrado. A correção não foi testada na Devel.

## 25/11/2026 — Revisão da conferência de citações e do prompt (v3)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5), com Claude in Chrome para repetir o teste na página da Devel.
- **Tarefa** — Executar o C01 na imagem v2, registrar os resultados e revisar a conferência de citações e o prompt a partir deles.
- **Resultado aproveitado** — Registro das execuções em `AVALIACAO.md` e `EVOLUCAO.md`; conferência por linha “Trecho de apoio:” que aceita aspas retas e avisa quando não há trechos; prompt com exemplo, regra no fim e pergunta sobre o fuso.
- **Verificação** — Testes locais com a resposta real da Devel e casos de borda, mais regressão do terminal e da página contra um servidor Ollama falso. A v3 ainda não foi reconstruída nem testada na Devel. A afirmação de que o exemplo no prompt melhora o resultado é uma hipótese não confirmada.

## 23/11/2026 — Terminal chamando o Ollama (issue #4)

- **Ferramenta e modelo** — Claude Code (Claude Sonnet 5.5).
- **Tarefa** — Mover o prompt para `prompt.py`, extrair a lógica comum para `analise.py`, fazer o terminal chamar o Ollama, ajustar a conferência de citações à resposta real, transformar a página da Devel em interface com campo de texto (decisão do aluno, após ler o guia da plataforma) e criar `.env.example` e `requirements.txt`.
- **Resultado aproveitado** — `prompt.py` e `analise.py` compartilhados entre terminal e página; `main.py` com a opção `--simulado`; conferência que ignora quebras de linha; instrução pedindo citações entre aspas curvas; página com validação, texto escapado e logs sem o conteúdo do enunciado.
- **Verificação** — Execução do `main.py` e da página contra um servidor Ollama falso local (resposta normal, HTTP 500, servidor fora do ar, variáveis ausentes, entrada vazia, acima do limite e `--simulado`). A chamada ao Ollama institucional ainda não foi testada com este código, e `Dockerfile` e `.dockerignore` foram atualizados sem reconstruir a imagem, porque o Docker do computador do aluno não abriu.

## Revisão da instrução do C01

- **Ferramenta e modelo** — Codex (GPT-6.1).
- **Tarefa e resultado aproveitado** — Revisar a instrução após respostas genéricas e uma tentativa sem texto. A revisão delimitou o enunciado e detalhou o formato e os critérios do checklist.
- **Verificação** — A chamada foi conferida com cliente simulado e a imagem foi exportada. A causa da resposta vazia e a qualidade da nova saída ainda precisam ser verificadas na Devel.

## 09/11/2026 — Diagnóstico da integração com a Devel

- **Ferramenta e modelo** — Codex (GPT-6.1).
- **Tarefa** — Diagnosticar a falha de certificado e preparar uma imagem para testar a comunicação com o Ollama usando o C01 fictício.
- **Resultado aproveitado** — Opção temporária no cliente Python, ativada por variável de ambiente, e reconstrução da imagem Docker. A sugestão de usar `PYTHONHTTPSVERIFY=0` foi descartada por se aplicar ao CPython 2.7 e a imagem usar Python 3.12.
- **Verificação** — A imagem foi construída e exportada. O teste na Devel retornou HTTP 502 inicialmente e, em tentativa posterior, exibiu uma resposta do modelo. A validação com o certificado oficial e a avaliação completa da saída ficaram pendentes. Veja o [registro de evolução](EVOLUCAO.md).

