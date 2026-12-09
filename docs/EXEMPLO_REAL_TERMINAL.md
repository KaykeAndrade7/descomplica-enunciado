# Exemplo real: terminal chamando o Ollama institucional

Execução de 09/12/2026 no computador do aluno, pelo [túnel](../infra/tunel_devel/README.md), com o modelo `qwen3.5:9b-q4_K_M`, `OLLAMA_NOME_SERVIDOR=llm-internal.softex` e `OLLAMA_TESTE_SEM_VERIFICACAO_TLS=1` (certificado não verificado, uma limitação conhecida). É **uma** execução: não mede frequência nem qualidade média. O texto abaixo foi copiado do terminal; a primeira letra da primeira linha ("C") não veio na cópia e foi restaurada a partir do código (`main.py`).

## Entrada (caso fictício C01)

```text
Crie um programa Python que leia uma lista de números e mostre a média.
Entregue o código-fonte e um README com instruções de execução.
Envie os arquivos até 18/11/2026 às 23h59.
```

## Saída

```text
Checklist gerado pelo modelo. Confira cada item no enunciado original.
Item sem trecho de apoio não está confirmado. A conferência verifica se o trecho existe no enunciado, não se ele sustenta o item.

Objetivo
Criar um programa em Python capaz de ler uma lista de números e exibir o cálculo da média desses valores, resultando na exibição do valor final ao usuário. Trecho de apoio: "Crie um programa Python que leia uma lista de números e mostre a média."

Entregáveis e requisitos
Entregar código-fonte do programa escrito em Python com funcionalidade para ler dados numéricos e calcular/mostrar a média. Trecho de apoio: "Entregue o código-fonte".
Entregar um arquivo README contendo instruções detalhadas sobre como executar o programa. Trecho de apoio: "e um README com instruções de execução."

Prazo
Enviar os arquivos até 18/11/2026 às 23h59. Trecho de apoio: "Envie os arquivos até 18/11/2026 às 23h59."

Pontos a esclarecer
Qual idioma ou variante do Python é exigida para o código-fonte? Trecho de apoio: [Não foi possível verificar no enunciado]
Em qual plataforma ou sistema operacional as instruções de execução devem ser válidas? Trecho de apoio: [Não foi possível verificar no enunciado]
O arquivo README deve incluir dependências externas necessárias para rodar o programa? Trecho de apoio: [Não foi possível verificar no enunciado]
```

## O que se observa

- O objetivo, os dois entregáveis e o prazo trazem trechos que existem no enunciado.
- Os três itens de "Pontos a esclarecer" saíram marcados como não verificados. São perguntas que o enunciado não sustenta; a marca mostra que a conferência funciona, mas as perguntas em si têm pouco valor para um enunciado tão curto.
- A conferência verifica que o trecho existe, não que ele sustenta o item.
