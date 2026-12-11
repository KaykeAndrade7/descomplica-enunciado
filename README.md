# Descomplica Enunciado

Projeto P0 — TrendsIA, de Kayke Andrade.

**Estado atual (nível Avançado)** — O terminal (`main.py`) lê o enunciado, consulta o Ollama institucional e mostra o checklist com os trechos de apoio conferidos. Uma execução real do C01 pelo terminal foi feita em 09/12/2026 ([exemplo](docs/EXEMPLO_REAL_TERMINAL.md)). Na Devel, uma página web com a mesma lógica foi testada até a imagem v7 com os casos fictícios C01 a C06, com falhas registradas na [avaliação](docs/AVALIACAO.md), como uma condição perdida no C06. As falhas previsíveis têm mensagens próprias e 68 testes automatizados, que não chamam o modelo. O certificado do serviço interno não é verificado, uma limitação registrada abaixo. O endereço do Ollama institucional só é acessível de dentro da Devel; por isso, o terminal chama o modelo por um [túnel SSH com Cloudflare](infra/tunel_devel/README.md) (com a verificação de certificado desativada, registrada como limitação), ou usa um Ollama acessível a partir da sua máquina, ou `--simulado`. No nível Avançado, o tempo limite, a temperatura e o limite de tokens passaram a ser configuráveis por variáveis de ambiente, os registros guardam só metadados e a reprodução em ambiente limpo foi validada em 11/12/2026. O [relatório de execução](RELATORIO_EXECUCAO.md) reúne a evolução por nível, as decisões, os testes, as falhas, o uso de IA e a reflexão final.

## Problema

Estudantes precisam identificar entregáveis, requisitos e prazos em enunciados longos, porque essas informações ficam espalhadas entre explicações e orientações, aumentando o risco de esquecer algo na entrega.

## Solução pretendida

Aplicação Python local que recebe um enunciado colado no terminal e apresenta uma lista de conferência organizada por entregáveis, requisitos/restrições, prazos explícitos e pontos a esclarecer.

Cada item extraído deve incluir um trecho de apoio copiado do texto recebido. Informações ausentes serão indicadas como “não identificado no texto”; ambiguidades serão sinalizadas. A lista não declara que uma exigência já foi cumprida.

A entrada será encerrada com `FIM` em uma linha isolada. Se um trecho de apoio não for localizado no texto recebido, o item terá o aviso “Não foi possível verificar no enunciado” e não será apresentado como requisito confirmado. O objetivo é produzir citações fiéis; essa verificação é uma proteção para eventuais erros.

Um LLM será utilizado para interpretar instruções com redações variadas e reunir requisitos espalhados pelo texto. A conferência final permanece com o estudante.

## Escopo

- Um enunciado textual por envio, colado em um campo de texto na página (Devel) ou digitado no terminal.
- Um único LLM, o Ollama institucional. O guia da plataforma informa que seu endereço só é acessível por aplicações dentro da Devel.
- Sem leitura de PDF ou acesso a links.
- A página web foi adotada na Devel porque o portal só executa containers e não oferece terminal interativo. Veja [Decisões](docs/DECISOES.md).
- Sem inventar obrigações ou transformar estimativas de duração em datas de entrega.

## Estrutura do código

Cada arquivo tem uma responsabilidade:

| Responsabilidade | Arquivo |
|---|---|
| Captura e validação da entrada (vazia, limite de 10.000 caracteres) | `entrada.py` |
| Carregamento e validação da configuração (`OLLAMA_URL`, `OLLAMA_MODELO`, `OLLAMA_TOKEN`) | `configuracao.py` |
| Preparação da solicitação (instrução enviada ao modelo) | `prompt.py` |
| Chamada ao modelo (`/api/chat`) | `ollama_cliente.py` |
| Tratamento da resposta, das falhas e conferência dos trechos de apoio | `analise.py` |
| Apresentação: terminal | `main.py` |
| Apresentação: página web e organização por seção | `teste_devel.py`, `apresentacao.py` |

## Documentação

### Executar na Devel (página web)

1. Construa a imagem e exporte o TAR com `docker build` e `docker save`.
2. Envie o TAR no portal e configure a porta interna `8080`.
3. Em **Editar**, defina `OLLAMA_URL` e `OLLAMA_MODELO`, uma por linha, no formato `NOME=valor` (nomes no `.env.example`). As alterações valem no próximo início do container.
4. Inicie o container, abra o endereço e a porta pública mostrados no dashboard, cole o enunciado e clique em **Gerar checklist**. O link "Usar o exemplo fictício C01" preenche o campo.

O log do container registra apenas metadados (tamanho da consulta e resultado), nunca o texto do enunciado. A opção `OLLAMA_TESTE_SEM_VERIFICACAO_TLS=1` é temporária e desativa a validação do certificado; veja [Evolução](docs/EVOLUCAO.md).

### Instalação

Não há pacotes para instalar: o projeto usa só a biblioteca padrão do Python (3.10 ou superior). Basta obter o código e entrar na pasta:

```powershell
git clone https://github.com/KaykeAndrade7/descomplica-enunciado.git
cd descomplica-enunciado
python --version
```

Um ambiente virtual não é necessário. Se quiser isolar mesmo assim, `python -m venv .venv` funciona, e depois use `.\.venv\Scripts\python.exe` no lugar de `python` nos comandos abaixo. Num ambiente virtual novo, `pip list` mostra só o `pip`, o que confirma que nada precisa ser instalado.

### Versões

- **Python:** 3.10 ou superior. Verificado no Python 3.13 (computador de desenvolvimento) e no 3.12 (imagem Docker `python:3.12-slim` da Devel).
- **Bibliotecas:** nenhuma externa. O programa usa só a biblioteca padrão: `urllib` e `ssl` (chamada ao modelo), `http.server` (página), `json`, `re`, `logging` e `unittest` (testes). Veja `requirements.txt`.
- **Modelo:** `qwen3.5:9b-q4_K_M`, no Ollama institucional.

### Configuração

O programa lê variáveis de ambiente; o `.env.example` mostra os nomes e não é carregado sozinho.

| Variável | Obrigatória | Padrão | Efeito |
|---|---|---|---|
| `OLLAMA_URL` | sim | — | Endereço base do servidor Ollama |
| `OLLAMA_MODELO` | sim | — | Nome do modelo |
| `OLLAMA_TOKEN` | não | vazio | Credencial, só para servidores que exigem (`Bearer`) |
| `OLLAMA_NOME_SERVIDOR` | não | vazio | Nome enviado no cabeçalho `Host` (necessário pelo túnel) |
| `OLLAMA_TIMEOUT` | não | 120 | Tempo limite da chamada, em segundos (1 a 600) |
| `OLLAMA_TEMPERATURA` | não | do modelo | Parâmetro `temperature` do Ollama (0 a 2) |
| `OLLAMA_MAX_TOKENS` | não | do modelo | Parâmetro `num_predict`: máximo de tokens gerados (inteiro maior que zero) |
| `LOG_NIVEL` | não | `WARNING` | `DEBUG`, `INFO`, `WARNING`, `ERROR` ou `CRITICAL` |
| `OLLAMA_TESTE_SEM_VERIFICACAO_TLS` | não | vazio | `1` desativa a verificação do certificado (limitação conhecida) |

`temperature` e `num_predict` são opções do `/api/chat` do Ollama, documentadas na [API](https://github.com/ollama/ollama/blob/main/docs/api.md) e na [referência do Modelfile](https://github.com/ollama/ollama/blob/main/docs/modelfile.mdx). Quando não são definidos, o campo `options` nem é enviado e valem os padrões do modelo. Os limites de 0 a 2 (temperatura) e de 1 a 600 segundos (tempo limite) são escolhas deste projeto. Um valor inválido é recusado antes de qualquer envio, com uma mensagem que cita só o nome da variável.

### Registros (logs)

Com `LOG_NIVEL=INFO`, o programa escreve na saída de erro (`stderr`) duas linhas por consulta, só com metadados:

```text
2026-12-10 13:04:41,291 INFO Consulta iniciada: 39 caracteres, modelo falso, timeout 30s, temperatura 0.2, limite de tokens 300.
2026-12-10 13:04:41,338 INFO Consulta concluída em 0.0s: resposta de 54 caracteres, 1 trechos de apoio, 0 não verificados.
```

Os registros **não** contêm o enunciado, a resposta, a credencial nem o endereço do servidor; testes automatizados conferem isso. Uma consulta que falha registra a mesma mensagem mostrada ao usuário, que também não expõe segredos. Na Devel, `LOG_NIVEL=INFO` junto das outras variáveis deve mostrá-los nos Logs do container, mas isso ainda não foi verificado lá com esta versão da imagem.

### Executar no terminal

Use Python 3.10 ou superior. O projeto usa apenas a biblioteca padrão (veja `requirements.txt`) e foi verificado no Python 3.13.

O endereço e o modelo ficam fora do código, em variáveis de ambiente. O `.env.example` mostra os nomes; o programa não carrega esse arquivo sozinho. Isso exige um Ollama acessível a partir da sua máquina; o da Devel só é, pelo [túnel](infra/tunel_devel/README.md), que também usa `OLLAMA_NOME_SERVIDOR` (nome enviado no cabeçalho `Host`, opcional). No PowerShell, defina as variáveis na sessão atual e execute:

```powershell
$env:OLLAMA_URL = "<endereço do servidor Ollama>"
$env:OLLAMA_MODELO = "<nome do modelo>"
python -B main.py
```

Cole o enunciado e finalize com `fim` em uma linha separada. O programa envia o texto ao modelo e mostra o checklist. Cada trecho de apoio é conferido no enunciado, em aspas curvas ou retas, inclusive com aspas sem fechar e em linhas formadas só por uma citação. Diferenças de espaços e quebras de linha são ignoradas; maiúsculas, acentos e a pontuação dentro de aspas pareadas precisam coincidir. Em trechos sem aspas ou com aspas sem par, pontos, ponto e vírgula e espaços nas pontas são ignorados. Uma citação entre aspas é conferida mesmo que continue em até três linhas seguintes. Trechos não encontrados e rótulos vazios aparecem como “[Não foi possível verificar no enunciado]”. A conferência não alcança citações no meio de uma frase sem o rótulo, itens sem nenhum trecho nem o sentido da afirmação; por isso o resultado avisa que item sem trecho não está confirmado. Na página, o resultado aparece separado por seção, com os trechos recuados abaixo de cada item e os avisos destacados. Se a resposta não trouxer nenhum trecho de apoio, o programa avisa no topo que nada foi verificado. Se as variáveis não estiverem definidas, ou se a chamada falhar, o programa mostra uma mensagem e termina.

### Executar a demonstração simulada

Sem acesso ao modelo, a demonstração usa a resposta de exemplo do C01:

```bat
python -B main.py --simulado
```

Cole o exemplo abaixo e finalize com `fim` em uma linha separada.

```text
Crie um programa Python que leia uma lista de números e mostre a média.
Entregue o código-fonte e um README com instruções de execução.
Envie os arquivos até 18/11/2026 às 23h59.
fim
```

O terminal exibe **Resposta simulada — C01**, seguida de objetivo, entregáveis e requisitos, prazo e pontos a esclarecer. O checklist vem do [gabarito do C01](docs/EXEMPLO_RESPOSTA.md). Para outro enunciado válido, o terminal informa que a demonstração usa o C01.

### Testes automatizados

Rodam sem chamar um LLM. Na pasta do projeto:

```powershell
python -B -m unittest discover -s tests -t .
```

As falhas abaixo são **simuladas**: um servidor falso local faz o papel do Ollama, ou o erro é provocado no teste.

| Situação | Comportamento esperado | Origem |
|---|---|---|
| Variáveis ausentes ou só com espaços | Orienta a configuração; nada é enviado | Simulada |
| `OLLAMA_URL` sem `http`/`https`, sem servidor ou com porta inválida | “OLLAMA_URL inválida” | Simulada |
| Credencial ausente (HTTP 401 sem `OLLAMA_TOKEN`) | Pede para definir `OLLAMA_TOKEN` | Simulada |
| Credencial inválida (HTTP 401 ou 403) ou mal formada | Informa a recusa sem mostrar o valor | Simulada |
| HTTP 404; 502, 503 ou 504; outro erro HTTP | Endereço ou modelo; serviço indisponível; código do erro | Simulada |
| Conexão recusada ou interrompida | Mensagem de falha de conexão | Simulada |
| Tempo esgotado; certificado não aceito | Mensagem própria para cada caso | Simulada |
| Resposta HTML, formato inesperado ou sem texto | Mensagem sobre a resposta | Simulada |
| `OLLAMA_TIMEOUT`, `OLLAMA_TEMPERATURA` ou `OLLAMA_MAX_TOKENS` inválidos | Mensagem com o nome da variável, sem o valor; nada é enviado | Simulada |
| Parâmetros configurados e tempo limite | `options` e o tempo limite chegam como definidos; sem eles, `options` não é enviado | Simulada |
| Registros de uma consulta, com sucesso e com falha | Só metadados; sem enunciado, resposta, credencial ou endereço | Simulada |

Falhas observadas em uso real estão em [Evolução](docs/EVOLUCAO.md): certificado recusado, HTTP 502 e resposta sem texto na Devel, e endereço institucional não encontrado fora dela.

`OLLAMA_TOKEN` é opcional. O Ollama institucional não exigiu credencial; a variável existe para servidores que exigem e é enviada como `Authorization: Bearer`.

### O que é real e o que é simulado

| Situação | Como foi demonstrada | Real ou simulada |
|---|---|---|
| Entrada válida, resposta útil pelo terminal | Execução do C01 pelo túnel em 09/12/2026 ([exemplo](docs/EXEMPLO_REAL_TERMINAL.md)) | **Real** (uma execução) |
| Entrada válida, resposta útil pela página | C01 a C06 na Devel, imagens v2 a v7 ([avaliação](docs/AVALIACAO.md), [evolução](docs/EVOLUCAO.md)) | **Real** |
| Entrada vazia ou acima do limite | `tests/test_entrada.py` e verificações locais | Local, sem modelo |
| Credencial ausente e inválida | `tests/test_falhas.py` com servidor falso (o serviço institucional não exige credencial) | **Simulada** |
| Configuração ausente ou inválida | `tests/test_falhas.py` | Simulada |
| Indisponibilidade (HTTP 404, 502, 503, 504), conexão recusada ou interrompida, tempo esgotado, certificado não aceito, resposta vazia ou em formato inesperado | `tests/test_falhas.py`, com servidor falso ou erro provocado | Simulada |
| Certificado recusado, HTTP 502 e resposta sem texto | Observados na Devel durante os testes ([evolução](docs/EVOLUCAO.md)) | **Real**, espontânea |
| Conferência dos trechos de apoio | `tests/test_trechos.py` e respostas reais guardadas | Local, com texto fictício |
| Cabeçalho `Host` pelo túnel | `tests/test_falhas.py` e `curl` pelo túnel | Simulada e real |

### Verificações locais

| Cenário | Resultado observado |
|---|---|
| Várias linhas com acentos, espaços e linhas em branco | Conteúdo preservado até o marcador. |
| Entrada termina sem marcador | O leitor devolve o conteúdo recebido. |
| Entrada vazia, apenas espaços ou quebras | A validação informa que o enunciado está vazio. |
| 10.000 e 10.001 caracteres | O primeiro é aceito. O segundo é recusado com a contagem e o limite. |
| Opção inválida, nova tentativa e saída | O menu se repete após opção inválida. A opção 1 recebe novo texto e a opção 2 encerra. |
| Interrupção simulada por Ctrl+C | O programa informa que a entrada foi cancelada. |
| C01 e enunciado diferente | O primeiro exibe o checklist simulado. O segundo recebe o aviso da demonstração. |
| Citação presente e citação inventada para o teste | A primeira é preservada. A segunda é substituída por “Não foi possível verificar no enunciado”. |
| Citação que atravessa uma quebra de linha do enunciado | A conferência ignora diferenças de espaços e quebras de linha; a citação é aceita. |
| Servidor Ollama falso local (resposta normal) | O terminal envia o modelo, `think: false` e o enunciado delimitado, e mostra o checklist com a citação inventada marcada. |
| Servidor falso devolvendo HTTP 500; servidor fora do ar | Mensagem compreensível e término com código 1. |
| Variáveis `OLLAMA_URL` e `OLLAMA_MODELO` ausentes | Mensagem orientando a configuração e término com código 1. |
| Página: GET, link do C01 e envio com quebras `\r\n` | A página mostra o campo de texto, o link preenche o C01 e o envio devolve o checklist verificado (servidor falso). |
| Página: enunciado vazio e com 10.001 caracteres | A página mostra a mesma mensagem de validação do terminal, sem consultar o modelo. |
| Página: servidor falso com HTTP 500; texto com `<script>` | Mensagem de erro na página; o texto é exibido escapado. |
| Página: conteúdo dos logs | Só tamanho e resultado da consulta; o texto do enunciado não é registrado. |
| Resposta real da Devel (3ª execução, aspas retas) | As três citações verdadeiras são mantidas; uma citação reta inventada é marcada. |
| Linha "Trecho de apoio:" com aspas curvas, aspas retas ou sem aspas | Cada forma é conferida no enunciado; aspas retas em prosa fora dessas linhas não são alteradas. |
| Resposta sem nenhum "Trecho de apoio:" | Aviso no topo de que nada foi verificado; com ao menos um trecho, sem aviso. |
| "Trecho de apoio:" no meio da linha (formato visto na v3) | Citações verdadeiras mantidas; inventadas marcadas. |

As verificações usam texto fictício e execução local. A conferência de citações verifica a presença literal do trecho. A interpretação é avaliada pelos critérios e exemplos do projeto.

### Limitações conhecidas

- **Certificado não verificado.** O serviço interno apresenta um certificado que não corresponde ao endereço; as chamadas reais usam `OLLAMA_TESTE_SEM_VERIFICACAO_TLS=1`. A identidade do servidor não é confirmada. O suporte aceitou o registro como limitação em 02/12/2026.
- **A chamada real pelo terminal depende do túnel**: endereço temporário, um container por vez na Devel (a página web fica fora enquanto ele roda) e a Cloudflare no caminho.
- **O terminal foi demonstrado com uma execução real** (C01); a página, com C01 a C06, uma a poucas execuções por caso.
- A conferência verifica a presença literal do trecho, não se ele sustenta a afirmação, e não alcança itens sem trecho.
- Falhas de conteúdo do modelo (condição perdida no C06, perguntas sem base no texto, requisito não listado) estão na [avaliação](docs/AVALIACAO.md).
- **Entrada redirecionada no Windows.** Colando o enunciado no terminal, como indicado acima, os acentos chegam certos. Se a entrada vier de um arquivo ou de um pipe, o Python lê em `cp1252` e os acentos de um texto em UTF-8 se corrompem (a demonstração simulada deixa de reconhecer o C01). Num teste feito com outro programa em Python, enviando bytes UTF-8, a demonstração funcionou com `PYTHONUTF8=1`; pelo pipe do PowerShell 5.1 não consegui fazê-la funcionar. Por isso, cole o texto no terminal. Observado na validação em ambiente limpo de 11/12/2026.
- O Ollama institucional aceitou `temperature` e `num_predict` (C01, 10/12/2026). O limite de tokens foi obedecido: com 20 tokens, a resposta saiu cortada, com 79 caracteres. O efeito da `temperature` não foi observado, e o efeito dos parâmetros sobre a qualidade do checklist não foi medido.

### Referências do projeto

- [Relatório de execução](RELATORIO_EXECUCAO.md)
- [Decisões e próximos passos](docs/DECISOES.md)
- [Evolução do projeto e testes na Devel](docs/EVOLUCAO.md)
- [Registro de uso de IA](docs/USO_DE_IA.md)
- [Organização: Project, issues, milestones e releases](docs/ORGANIZACAO.md)
- [Contrato de entrada](docs/CONTRATO_ENTRADA.md)
- [Formato da resposta e critérios de avaliação](docs/AVALIACAO.md)
- [Exemplo real do terminal](docs/EXEMPLO_REAL_TERMINAL.md)
- [Túnel até o Ollama institucional](infra/tunel_devel/README.md)
- [Notas da release p0-intermediario](docs/RELEASE_P0_INTERMEDIARIO.md)
