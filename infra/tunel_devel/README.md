# Túnel até o Ollama institucional (terminal)

O endereço do Ollama institucional só é acessível de dentro da Devel. Para usar o `main.py` no computador local, um container na Devel serve de ponte: ele roda um servidor SSH e o `cloudflared`, que publica esse SSH em um endereço temporário `*.trycloudflare.com`. No computador, o SSH abre a porta `127.0.0.1:19001` e encaminha cada requisição até `llm-internal.softex:9001`.

```text
main.py ──► 127.0.0.1:19001 ══ SSH via Cloudflare Tunnel ══► container na Devel ──► llm-internal.softex:9001
```

A solução foi adaptada do tutorial de Lucas da Silva Ferreira no fórum do P0 (16/11/2026). O suporte confirmou em 02/12/2026 que ela vale para o P0, com a verificação de certificado desativada registrada como limitação.

## Limitações

- **Certificado não verificado.** O serviço interno apresenta um certificado que não corresponde ao endereço; a chamada usa `OLLAMA_TESTE_SEM_VERIFICACAO_TLS=1`. A identidade do servidor não é confirmada.
- **Um container por vez na Devel.** Enquanto o túnel estiver no ar, a página web do projeto fica fora.
- **Endereço temporário.** O endereço `*.trycloudflare.com` muda a cada início do container e precisa ser copiado dos logs.
- **Dependência de terceiros.** O caminho passa pela Cloudflare, e o terminal com o SSH precisa ficar aberto durante o uso.

## Segredos

A chave privada (`ssh_keys/`) e a cópia da chave pública ficam fora do Git (`.gitignore`). O TAR também. Nunca versione o endereço do túnel.

## Passo a passo (PowerShell, na raiz do projeto)

### 1. Instalar o cloudflared

```powershell
winget install --id Cloudflare.cloudflared
```

Feche e abra o terminal e confira com `cloudflared --version`.

### 2. Criar o par de chaves

```powershell
New-Item -ItemType Directory -Force infra\tunel_devel\ssh_keys
ssh-keygen -t ed25519 -f infra\tunel_devel\ssh_keys\chave_tunel_devel
Copy-Item infra\tunel_devel\ssh_keys\chave_tunel_devel.pub infra\tunel_devel\
```

### 3. Construir e exportar a imagem

```powershell
docker build --tag descomplica:tunel-v1 infra\tunel_devel
docker save --output descomplica-tunel-v1.tar descomplica:tunel-v1
```

### 4. Enviar e iniciar na Devel

Envie o TAR com a porta `8080` (o formulário exige uma porta, mas o túnel não a usa) e sem variáveis de ambiente. Inicie o container, abra **Logs** e copie o endereço `https://….trycloudflare.com`.

### 5. Abrir o encaminhamento (deixe este terminal aberto)

Troque `<endereco>` pelo nome copiado, sem `https://`:

```powershell
ssh -i infra\tunel_devel\ssh_keys\chave_tunel_devel -o "ProxyCommand=cloudflared access ssh --hostname %h" -o ExitOnForwardFailure=yes -o StrictHostKeyChecking=accept-new -L 127.0.0.1:19001:llm-internal.softex:9001 -N tunel_devel@<endereco>.trycloudflare.com
```

Sem mensagem depois da frase da chave significa que o encaminhamento está ativo. `Ctrl+C` encerra.

### 6. Usar o programa (outro terminal)

```powershell
$env:OLLAMA_URL = "https://127.0.0.1:19001"
$env:OLLAMA_MODELO = "qwen3.5:9b-q4_K_M"
$env:OLLAMA_NOME_SERVIDOR = "llm-internal.softex"
$env:OLLAMA_TESTE_SEM_VERIFICACAO_TLS = "1"
python -B main.py
```

`OLLAMA_NOME_SERVIDOR` é necessário: o servidor da Devel (nginx) escolhe o serviço pelo cabeçalho `Host`. Em 02/12/2026, `GET /api/tags` pelo túnel devolveu **404 do nginx** com `Host: 127.0.0.1` e **a lista de modelos** com `Host: llm-internal.softex`.
