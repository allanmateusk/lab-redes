# Central de Avisos da Turma — Lab de Redes

**Disciplina:** Laboratório de Desenvolvimento de Aplicações Móveis e Distribuídas  
**Unidade:** U0 — Nivelamento de Redes de Computadores e Sistemas Operacionais  
**Aluno:** Allan Mateus Arruda

## Objetivo

Este repositório implementa uma central de avisos da turma em quatro protocolos:

| Parte | Protocolo | Porta |
|-------|-----------|-------|
| A | TCP | 5000 |
| B | UDP | 5001 |
| C | Multicast | 4446 |
| D | WebSocket (Java) | 8887 |
| D | WebSocket (Python) | 8888 |

**OFFSET = 0** (portas base, sem ajuste de matrícula).

## Pré-requisitos

1. Java JDK 17+ (`java -version`)
2. Maven 3.8+ (`mvn -version`) — só para WebSocket em Java
3. Python 3.10+ (`python --version`)
4. Git for Windows

## Estrutura

```
lab-redes/
├── java/{tcp,udp,multicast,websocket}
├── python/{tcp,udp,multicast,websocket}
├── evidencias/{tcp,udp,multicast,websocket}
├── RESPOSTAS.md
├── ROTEIRO_PRINTS.md
└── README.md
```

## Como executar

### Parte A — TCP

```powershell
# Java
cd java/tcp
javac ServidorTCP.java ClienteTCP.java
java ServidorTCP    # terminal 1
java ClienteTCP     # terminal 2

# Python
cd python/tcp
python servidor_tcp.py    # terminal 1
python cliente_tcp.py     # terminal 2
```

Digite `hora` para receber o horário do servidor. Digite `sair` para encerrar.

### Parte B — UDP

```powershell
# Java
cd java/udp
javac ServidorUDP.java ClienteUDP.java
java ServidorUDP
java ClienteUDP

# Python
cd python/udp
python servidor_udp.py
python cliente_udp.py
```

### Parte C — Multicast

Abra os clientes **antes** do servidor.

```powershell
# Java
cd java/multicast
javac ServidorMulticast.java ClienteMulticast.java
java ClienteMulticast    # terminal 1 e 2
java ServidorMulticast   # terminal 3

# Python
cd python/multicast
python cliente_multicast.py    # terminal 1 e 2
python servidor_multicast.py   # terminal 3
```

### Parte D — WebSocket

```powershell
# Java
cd java/websocket
mvn compile exec:java -Dexec.mainClass=MuralServidor   # terminal 1
mvn compile exec:java -Dexec.mainClass=MuralCliente    # terminal 2 e 3

# Python
cd python/websocket
pip install -r requirements.txt
python mural_servidor.py    # terminal 1
python mural_cliente.py     # terminal 2 e 3
```

## Evidências (prints)

Os 8 prints de execução ficam em `evidencias/`.

**Gerar automaticamente (Python):**

```powershell
cd lab-redes
python scripts/gerar_evidencias.py
```

O script roda os programas Python de verdade e salva PNGs com `Get-Date`. Se o JDK estiver no PATH, ele também gera os prints Java.

**Captura manual:** siga [`ROTEIRO_PRINTS.md`](ROTEIRO_PRINTS.md). Use isso para os prints Java se o JDK/Maven não estiver instalado.

## Alerta — Firewall do Windows

Na primeira execução de cada servidor, o Firewall pode pedir permissão. Clique em **Permitir acesso**. Sem isso, as mensagens não chegam.

## Uso de IA

Este repositório foi organizado com apoio de IA (Cursor/Claude) para estruturação, código e documentação. O aluno declara o uso e pode explicar qualquer trecho entregue.

## Respostas às perguntas

As 12 perguntas do roteiro estão em [`RESPOSTAS.md`](RESPOSTAS.md).
