Nível Intermediário do Descomplica Enunciado: a mesma aplicação do Básico, com responsabilidades separadas, tratamento das falhas previsíveis, configuração documentada e chamada real ao modelo pelo terminal.

## Mudanças desde `p0-basico`

- Código separado por responsabilidade: `entrada.py`, `configuracao.py`, `prompt.py`, `ollama_cliente.py`, `analise.py`, `apresentacao.py`, `main.py` e a página (`teste_devel.py`). Veja a tabela no README.
- Validação da configuração (`OLLAMA_URL`, `OLLAMA_MODELO`) e `OLLAMA_TOKEN` opcional, sem expor o valor.
- Mensagens próprias para credencial ausente e inválida, endereço ou modelo não encontrado, serviço indisponível, falha de conexão, tempo esgotado, certificado não aceito e resposta vazia ou em formato inesperado; término controlado.
- Conferência dos trechos de apoio ampliada: aspas retas e curvas, aspas sem par, rótulo vazio, citação em linhas seguintes e linha só com citação. Aviso no topo quando nenhum trecho foi verificado.
- Página com o checklist separado por seção, com os trechos abaixo dos itens e os avisos destacados.
- Acesso ao Ollama institucional pelo terminal por um túnel SSH com Cloudflare (`infra/tunel_devel/`), com `OLLAMA_NOME_SERVIDOR` para o cabeçalho `Host`.
- 51 testes automatizados, que não chamam o modelo.
- README, `.env.example`, `.gitignore`, exemplo real de entrada e saída e tabela de testes reais e simulados.

## Forma de executar

Instruções completas no README. Python 3.10 ou superior; o projeto usa só a biblioteca padrão.

- Testes: `python -B -m unittest discover -s tests -t .`
- Terminal sem modelo: `python -B main.py --simulado`
- Terminal com o modelo institucional: abrir o túnel (`infra/tunel_devel/README.md`), definir `OLLAMA_URL`, `OLLAMA_MODELO`, `OLLAMA_NOME_SERVIDOR` e `OLLAMA_TESTE_SEM_VERIFICACAO_TLS`, e executar `python -B main.py`
- Devel: construir a imagem, enviar o TAR, porta `8080` e as variáveis do `.env.example`

## Evidências

- **Chamada real pelo terminal:** C01 em 09/12/2026, modelo `qwen3.5:9b-q4_K_M`, uma execução ([exemplo](EXEMPLO_REAL_TERMINAL.md)).
- **Chamadas reais pela página na Devel:** C01 a C06, imagens v2 a v7 ([avaliação](AVALIACAO.md), [evolução](EVOLUCAO.md), saídas em `SAIDAS_V4.md` e `SAIDAS_V6.md`).
- **Testes automatizados:** 51 passaram (`python -B -m unittest discover -s tests -t .`, Python 3.13).
- **Credencial ausente e inválida:** demonstradas por testes com servidor falso, porque o serviço institucional não exigiu credencial.
- **Falhas reais observadas na Devel:** certificado recusado, HTTP 502 e resposta sem texto ([evolução](EVOLUCAO.md)).
- **Integração por pull request:** PRs 12 a 21 do repositório, entre 03/11 e 09/12/2026.

## Limitações

- **A verificação do certificado está desativada** nas chamadas reais (`OLLAMA_TESTE_SEM_VERIFICACAO_TLS=1`), porque o certificado do serviço interno não corresponde ao endereço. O suporte aceitou o registro como limitação em 02/12/2026.
- **O terminal depende do túnel**: endereço temporário, um container por vez na Devel e a Cloudflare no caminho.
- **Credenciais foram testadas só por simulação.**
- O terminal foi demonstrado com uma execução real; a página, com uma a poucas execuções por caso.
- Falhas de conteúdo do modelo seguem registradas na avaliação: condição perdida no C06, perguntas sem base no texto, requisito não listado.
- A conferência verifica a presença literal do trecho, não se ele sustenta a afirmação, e não alcança itens sem trecho.
- O tempo limite (120 s) ainda não é configurável e os logs são mínimos; ficam para o nível Avançado.
