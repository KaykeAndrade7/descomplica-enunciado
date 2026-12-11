# Relatório de execução  Descomplica Enunciado

Projeto P0  TrendsIA, de Kayke Andrade. Este relatório resume o que foi construído, decidido, testado e aprendido nos três níveis. Os detalhes e as saídas completas estão nos arquivos de [`docs/`](docs/), citados em cada seção.

## 1. Evolução por nível

| Nível | Marco | O que o projeto passou a fazer | Evidência principal |
|---|---|---|---|
| Básico | `p0-basico`, release de 30/11/2026 | Lê um enunciado colado no terminal, chama o Ollama e mostra um checklist com trechos de apoio conferidos no texto. Página web para a Devel com a mesma lógica. | Chamadas reais pela página na Devel (C01 a C06) e demonstração simulada no terminal. Sem testes automatizados. |
| Intermediário | `p0-intermediario`, release de 09/12/2026 | Código separado por responsabilidade, mensagens próprias para as falhas previsíveis, configuração validada, conferência de trechos ampliada e chamada real pelo terminal por um túnel. | 51 testes automatizados e uma execução real do C01 pelo terminal em 09/12/2026. |
| Avançado | `p0-avancado` | Tempo limite, temperatura e limite de tokens configuráveis sem alterar o núcleo, registros só com metadados, versões documentadas e validação em ambiente limpo. | 68 testes automatizados, duas execuções reais com os novos parâmetros e a reprodução em ambiente virtual novo. |

O percurso detalhado, com cada imagem testada na Devel, está em [Evolução](docs/EVOLUCAO.md). Notas de cada release: [Básico](docs/RELEASE_P0_BASICO.md) e [Intermediário](docs/RELEASE_P0_INTERMEDIARIO.md).

## 2. Decisões técnicas

| Decisão | Alternativa considerada | Justificativa |
|---|---|---|
| Cada item do checklist traz um trecho de apoio copiado do enunciado, e o programa confere se o trecho existe no texto. Trecho não encontrado recebe o aviso "Não foi possível verificar no enunciado". | Mostrar só uma lista resumida, sem citação. | Permite ao estudante conferir a origem de cada item e reduz o risco de uma exigência inventada passar como confirmada. A conferência só prova que o trecho existe, não que ele sustenta o item. |
| Enviar `think: false` na requisição ao Ollama. | Manter o modo de raciocínio do modelo e aumentar o limite de geração. | Na Devel, o diagnóstico mostrou `done_reason=length` com 3570 tokens e texto fora de `message.content`. Com `think: false`, o mesmo C01 devolveu o checklist. A causa é uma hipótese, e a repetibilidade não foi medida. |
| Voltar o prompt à versão da v5 e manter só a nova conferência de trechos. | Continuar com as regras novas do prompt da v6. | Na v6, uma execução do C01 declarou um prazo presente como não identificado, o C03 recebeu uma regra de participantes inventada e o C05 perdeu a duração. As mudanças foram feitas juntas, então não dava para isolar o efeito de cada uma. |
| Acessar o Ollama institucional pelo terminal por um container-ponte na Devel (SSH e Cloudflare Tunnel), com `OLLAMA_NOME_SERVIDOR` para o cabeçalho `Host`. | Manter só a página web na Devel. | O suporte informou que o P0 deve ser acessado pelo terminal e aceitou o túnel em 02/12/2026, com a verificação de certificado desativada registrada como limitação. O nginx escolhe o serviço pelo `Host`: pelo túnel, `127.0.0.1` devolveu 404 e `llm-internal.softex` listou os modelos. |
| Parâmetros do modelo e tempo limite por variáveis de ambiente opcionais. O campo `options` só é enviado quando algum parâmetro é definido. | Fixar valores no código ou enviar sempre `options` com padrões próprios. | Mantém o núcleo intacto e os padrões do modelo quando nada é configurado. `temperature` e `num_predict` constam na documentação oficial do Ollama. Os limites de 0 a 2 e de 1 a 600 s são escolhas do projeto. A decisão partiu de uma proposta do assistente de IA, aceita pelo aluno. |

Registro completo das decisões: [Decisões](docs/DECISOES.md).

## 3. Testes: esperado e obtido

"Real" significa que o modelo ou o serviço respondeu de verdade. "Simulada" significa servidor falso ou erro provocado no teste.

| Situação | Esperado | Obtido | Tipo |
|---|---|---|---|
| Suíte de testes automatizados | Passar sem chamar o modelo | 68 testes passaram (Python 3.13); no ambiente virtual novo, também 68 | Simulada |
| C01 pelo terminal, pelo túnel (09/12/2026) | Checklist com as quatro seções e trechos de apoio | Objetivo, dois entregáveis e prazo com trecho; três pontos a esclarecer sem verificação | Real, uma execução |
| C01 com `OLLAMA_TEMPERATURA=0.2` e `OLLAMA_MAX_TOKENS=400` (10/12/2026) | O servidor aceitar os parâmetros | Aceitos. 10,4 s, 5 trechos de apoio, 0 não verificados | Real, uma execução |
| C01 com `OLLAMA_MAX_TOKENS=20` | Resposta limitada | Resposta cortada (79 caracteres), sem trechos de apoio e com o aviso de que nada foi verificado | Real, uma execução |
| Túnel fechado | Mensagem de falha de conexão, sem derrubar o programa | `[WinError 10061]` tratado, linha de registro "Consulta falhou" e nenhuma exposição de dados | Real, não provocada de propósito |
| Credencial ausente ou recusada (HTTP 401 e 403) | Mensagem própria, sem mostrar o valor | Mensagens próprias confirmadas | Simulada (o serviço institucional não exigiu credencial) |
| `OLLAMA_TEMPERATURA`, `OLLAMA_TIMEOUT` ou `OLLAMA_MAX_TOKENS` inválidos | Recusa antes de enviar, citando só o nome da variável | Confirmado nos testes e no ambiente limpo | Simulada e real |
| Registros de uma consulta | Só metadados: sem enunciado, resposta, credencial nem endereço | Confirmado por testes, incluindo cenários de falha | Simulada |
| Ambiente limpo (11/12/2026) | Seguir só o README em ambiente virtual novo | Clone, venv, testes e demonstração simulada funcionaram. Duas diferenças no README foram corrigidas | Real |
| Páginas e casos C01 a C06 na Devel | Cobrir os itens do gabarito | Em geral os itens principais foram cobertos. Falhas de conteúdo na seção 4 | Real, uma a poucas execuções por caso |

## 4. Falhas reais e limitações

Falhas observadas em uso, preservadas nos registros:

- **Certificado recusado na Devel** (`CERTIFICATE_VERIFY_FAILED`). Foi tratado com uma opção temporária, `OLLAMA_TESTE_SEM_VERIFICACAO_TLS=1`, e permanece como limitação.
- **HTTP 502 e resposta sem texto na Devel.** A causa do 502 ficou sem confirmação. A resposta sem texto foi ligada, por hipótese, ao modo de raciocínio.
- **Condição "Se houver" perdida no C06** em uma de três execuções da v6, e requisito não listado no C05.
- **Invenção no C03 (v6)**: uma regra de participantes sem base no texto.
- **Conferência literal**: um trecho existir no enunciado não prova que ele sustenta a afirmação, e itens sem trecho não são identificados um a um.
- **Entrada redirecionada no Windows**: acentos corrompidos quando o texto não é colado no terminal.

Limitações vigentes:

- A verificação do certificado do serviço interno está desativada nas chamadas reais. O suporte aceitou o registro como limitação em 02/12/2026.
- O terminal depende do túnel: endereço temporário, um container por vez na Devel e a Cloudflare no caminho.
- O terminal foi demonstrado com poucas execuções reais; o efeito da `temperature` e dos parâmetros sobre a qualidade do checklist não foi medido.
- A validação em ambiente limpo foi feita na mesma máquina do desenvolvimento, sem outra pessoa.

Detalhes: [Avaliação](docs/AVALIACAO.md), [Evolução](docs/EVOLUCAO.md) e a seção de limitações do [README](README.md).

## 5. Uso de IA

Ferramentas usadas ao longo do projeto: Claude Code (Claude Sonnet 5.5), com Claude in Chrome para repetir testes na página da Devel; Codex (GPT-6.1) no diagnóstico inicial da integração e na revisão da instrução do C01; e o Graphify, que revisou os pull requests e comentou no código.

Os usos foram: planejar e escrever testes antes do código, implementar e corrigir, diagnosticar falhas, montar o túnel, refinar o prompt com testes no modelo, avaliar saídas contra o gabarito e redigir a documentação. O que foi aproveitado, o que foi descartado e como cada resultado foi verificado estão em [Uso de IA](docs/USO_DE_IA.md). Exemplos de correções e descartes: o script do tutorial do fórum que entra no portal com a senha do aluno não foi usado, e a promessa de que `PYTHONUTF8=1` resolvia a entrada redirecionada foi reescrita depois de a verificação mostrar que não resolvia no PowerShell 5.1.

A revisão, os testes e a decisão final de cada mudança foram do aluno.

## 6. Reflexão final

Neste projeto aprendi que um LLM não é só um agente conversador. Ele pode ser um resolvedor de problemas, especificado para cada problema. Em vez de pedir ao modelo uma resposta qualquer, eu o usei como um agente preparado para o problema que eu queria resolver: ler um enunciado e devolver um checklist com trechos de apoio. Quando o modelo é especificado assim, a solução do problema fica muito mais eficaz.

Também aprendi bastante sobre Docker e sobre o túnel da Cloudflare. Com o Docker, entendi como empacotar a aplicação em uma imagem e levá-la até a Devel. Com o túnel da Cloudflare, entendi como chegar ao modelo institucional a partir do terminal do meu computador.
