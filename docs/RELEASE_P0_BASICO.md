Primeiro fluxo funcional do Descomplica Enunciado: o texto de um enunciado vira uma lista de conferência com trechos de apoio.

## Mudanças

- Contrato de entrada e seis casos fictícios com gabarito.
- Leitura de várias linhas no terminal, encerrada por `fim`, com validação de entrada vazia e do limite de 10.000 caracteres.
- Chamada ao Ollama (`/api/chat`) com endereço e modelo em variáveis de ambiente.
- Página web para a Devel, com a mesma lógica do terminal.
- Conferência dos trechos de apoio no enunciado, com aviso para citações não localizadas.

## Forma de executar

Instruções completas no README. Requer Python 3.10 ou superior; o projeto usa só a biblioteca padrão.

- Terminal sem modelo: `python -B main.py --simulado`
- Terminal com modelo: definir `OLLAMA_URL` e `OLLAMA_MODELO` e executar `python -B main.py`
- Devel: construir a imagem, enviar o TAR, configurar a porta `8080` e as variáveis do `.env.example`

## Evidências

- Chamadas reais pela página na Devel, modelo `qwen3.5:9b-q4_K_M`: C01 três vezes e C02 a C06 uma vez com a imagem v4. Saídas em `docs/SAIDAS_V4.md` e avaliação em `docs/AVALIACAO.md`.
- Terminal: verificado com a resposta simulada do C01 e, antes da integração, com um servidor Ollama falso local.

## Limitações

- **A chamada real ao LLM pelo terminal ainda não foi demonstrada.** O endereço do Ollama institucional não foi encontrado fora da Devel. O suporte informou em 28/11/2026 que o acesso precisa ser pelo terminal; há uma dúvida de acompanhamento em aberto.
- Os testes na Devel usaram `OLLAMA_TESTE_SEM_VERIFICACAO_TLS=1`, que desativa a validação do certificado.
- No C06, a condição “Se houver” foi perdida e a opção de trabalhar sozinho ou em dupla foi omitida.
- No C05, um requisito não foi listado como tal. No C02, um uso recomendado não foi apresentado como opcional.
- Um rótulo de trecho vazio e citações em linhas sem o rótulo não são verificados.
- A presença literal de um trecho não comprova que ele sustenta a afirmação.
- O repositório ainda não tem testes automatizados.
