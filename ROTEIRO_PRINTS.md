# Roteiro de Prints — Lab de Redes

Guia para capturar os 8 prints exigidos pelo roteiro. Use **Windows Terminal** ou rode `chcp 65001` antes, para acentos corretos.

**Atalho automático (Python):** `python scripts/gerar_evidencias.py` — gera PNGs com saída real dos programas Python. Para Java, instale JDK 17+ e Maven, ou siga os passos manuais abaixo.

**Regra geral:** em cada print, deixe visível a saída de `Get-Date` em pelo menos um terminal.

**Atalho de captura:** `Win + Shift + S` → selecione a área com os terminais.

---

## Print 1 — `evidencias/tcp/tcp-java.png`

1. Abra 2 terminais PowerShell.
2. Terminal 1:
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\java\tcp"
   javac ServidorTCP.java ClienteTCP.java
   java ServidorTCP
   ```
3. Terminal 2:
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\java\tcp"
   java ClienteTCP
   ```
4. No cliente, digite: `oi`, `teste`, `hora`, `sair`.
5. Em um dos terminais, rode: `Get-Date`
6. Capture os dois terminais lado a lado. Salve como `tcp-java.png`.

---

## Print 2 — `evidencias/tcp/tcp-python.png`

1. Repita o processo com Python:
   ```powershell
   # Terminal 1
   cd "c:\Faculdade\Nova pasta\lab-redes\python\tcp"
   python servidor_tcp.py

   # Terminal 2
   cd "c:\Faculdade\Nova pasta\lab-redes\python\tcp"
   python cliente_tcp.py
   ```
2. Digite: `oi`, `teste`, `hora`, `sair`.
3. Rode `Get-Date`. Capture e salve como `tcp-python.png`.

---

## Print 3 — `evidencias/udp/udp-java.png`

1. Terminal 1 (servidor):
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\java\udp"
   javac ServidorUDP.java ClienteUDP.java
   java ServidorUDP
   ```
2. Terminal 2 (cliente):
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\java\udp"
   java ClienteUDP
   ```
3. Troque 2–3 mensagens normalmente.
4. Pare o servidor com `Ctrl+C`.
5. No cliente, envie uma mensagem com o servidor desligado. Observe o comportamento.
6. Rode `Get-Date`. Capture troca normal **e** teste com servidor off. Salve como `udp-java.png`.

---

## Print 4 — `evidencias/udp/udp-python.png`

1. Mesmo fluxo com Python:
   ```powershell
   python servidor_udp.py   # terminal 1
   python cliente_udp.py    # terminal 2
   ```
2. Troque mensagens, pare o servidor, envie com servidor off.
3. `Get-Date` → salve como `udp-python.png`.

---

## Print 5 — `evidencias/multicast/multicast-java.png`

1. Abra **3** terminais.
2. Terminais 1 e 2 (clientes):
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\java\multicast"
   javac ServidorMulticast.java ClienteMulticast.java
   java ClienteMulticast
   ```
3. Terminal 3 (servidor):
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\java\multicast"
   java ServidorMulticast
   ```
4. Confirme que os 2 clientes recebem os 5 avisos.
5. `Get-Date` → capture servidor + 2 clientes. Salve como `multicast-java.png`.

---

## Print 6 — `evidencias/multicast/multicast-python.png`

1. Mesmo com 3 terminais:
   ```powershell
   python cliente_multicast.py   # terminal 1 e 2
   python servidor_multicast.py  # terminal 3
   ```
2. `Get-Date` → salve como `multicast-python.png`.

---

## Print 7 — `evidencias/websocket/websocket-java.png`

1. Terminal 1 (servidor):
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\java\websocket"
   mvn compile exec:java -Dexec.mainClass=MuralServidor
   ```
2. Terminais 2 e 3 (clientes):
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\java\websocket"
   mvn compile exec:java -Dexec.mainClass=MuralCliente
   ```
3. Em um cliente, envie um aviso. Confirme que o outro recebe.
4. `Get-Date` → capture servidor + 2 clientes. Salve como `websocket-java.png`.

---

## Print 8 — `evidencias/websocket/websocket-python.png`

1. Instale dependência (uma vez):
   ```powershell
   cd "c:\Faculdade\Nova pasta\lab-redes\python\websocket"
   pip install -r requirements.txt
   ```
2. Terminal 1: `python mural_servidor.py`
3. Terminais 2 e 3: `python mural_cliente.py`
4. Envie aviso de um cliente. Confirme no outro.
5. `Get-Date` → salve como `websocket-python.png`.

---

## Depois de capturar

```powershell
cd "c:\Faculdade\Nova pasta\lab-redes"
git add evidencias/
git commit -m "docs(evidencias): adiciona prints de execução TCP/UDP/multicast/WebSocket"
```

## Se multicast não funcionar na rede

Teste na mesma máquina (localhost). Se ainda falhar, documente em `RESPOSTAS.md` (pergunta 3 da Parte C) e envie print da tentativa com `Get-Date` visível.
