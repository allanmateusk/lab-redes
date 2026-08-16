# Respostas — Lab de Redes

**Aluno:** Allan Mateus Arruda  
**Disciplina:** Laboratório de Desenvolvimento de Aplicações Móveis e Distribuídas  
**Lab:** U0 — Nivelamento de Redes de Computadores

> **Declaração de uso de IA:** este material foi organizado com apoio de IA (Cursor/Claude) para estruturação, implementação e revisão. As respostas abaixo refletem o comportamento observado no código e nos testes locais.

---

## Parte A — TCP

### 1. O que acontece se você iniciar o cliente antes do servidor?

O cliente dá erro de conexão recusada (`Connection refused`).

No TCP, o cliente tenta abrir uma conexão com o servidor. Se ninguém estiver escutando na porta, o sistema operacional recusa. O servidor precisa estar rodando **antes**, porque ele faz o `accept()` e só então aceita a conexão.

### 2. Qual mecanismo do TCP garante a ordem das mensagens?

O TCP usa **números de sequência** em cada segmento.

O receptor reordena os segmentos com base nesses números. Se um segmento chegar fora de ordem, o TCP espera e monta a sequência correta antes de entregar os dados à aplicação.

### 3. Dois clientes ao mesmo tempo — o código suporta?

**Não.** O servidor aceita **uma** conexão por vez.

No Java, o `servidor.accept()` bloqueia até um cliente conectar. O `while` de mensagens roda dentro desse único `Socket`. Só depois que esse cliente desconecta é que o servidor aceita outro.

No Python, `servidor.listen(1)` e um único `accept()` fazem a mesma coisa. O segundo cliente fica na fila ou recebe erro até o primeiro sair.

Para suportar vários clientes, seria preciso criar uma thread (ou processo) por conexão, ou usar um loop que chama `accept()` e delega cada cliente.

---

## Parte B — UDP

### 1. Mensagem com servidor desligado — o que acontece?

O cliente **envia** o datagrama e **não trava** na hora do envio.

No meu teste, ao tentar `receive()` depois de enviar com o servidor desligado, o cliente ficou esperando até dar timeout (ou eu interromper). O envio em si não falha, porque UDP não verifica se há alguém escutando.

Em TCP, o cliente tentaria o handshake e receberia conexão recusada imediatamente. UDP é **sem conexão**: não há handshake nem confirmação de que o destino existe.

### 2. Dois exemplos reais de aplicações UDP

**DNS:** consultas curtas de resolução de nomes. Se um pacote se perder, o cliente reenvia. Atrasar para garantir entrega (como no TCP) deixaria a navegação lenta.

**Streaming de vídeo/áudio (VoIP, jogos online):** perder um frame ou um pacote de áudio é aceitável; o importante é baixa latência. Reenviar com TCP causaria atraso perceptível.

### 3. Registrar "quem está conectado" no UDP — é possível?

**Sim, mas muda a arquitetura.**

O servidor UDP precisaria manter uma lista (IP + porta) de cada remetente que já mandou mensagem. A cada `receive()`, ele adiciona ou atualiza o registro. Para enviar avisos a todos, faria `sendto()` para cada entrada da lista — isso vira **unicast repetido**, não multicast nativo.

---

## Parte C — Multicast

### 1. Unicast 3 vezes vs multicast 1 vez

Com **unicast repetido**, o remetente envia 3 pacotes separados (um por destinatário). O tráfego na rede cresce linearmente com o número de clientes.

Com **multicast**, o remetente envia **um** pacote para o endereço de grupo. Os roteadores e switches replicam só onde há membros inscritos. O tráfego na origem não depende do número de destinatários.

### 2. O que é o TTL e por que importa?

**TTL (Time To Live)** limita quantos "saltos" (roteadores) o pacote pode atravessar.

No código Python, `IP_MULTICAST_TTL = 2` significa que o pacote não passa de 2 roteadores. Isso evita que o aviso vaze para toda a internet. Em rede local, TTL baixo mantém o tráfego no escopo do laboratório.

### 3. Cliente offline perde avisos anteriores?

**Sim, perde.**

Multicast não guarda histórico. Só quem está inscrito no grupo **no momento do envio** recebe o pacote. Se o cliente voltar depois, não há retransmissão automática — diferente de um servidor TCP/WebSocket que pode manter estado ou fila.

---

## Parte D — WebSocket

### 1. O que muda depois do handshake HTTP Upgrade?

A conexão TCP **continua aberta**, mas deixa de falar HTTP.

Antes: requisição/resposta HTTP (cabeçalhos, corpo, conexão fecha ou reabre). Depois do `Upgrade: websocket`: os dois lados trocam **frames WebSocket** bidirecionais em tempo real, sem repetir cabeçalhos HTTP a cada mensagem.

### 2. WebSocket vs Multicast — como alcançam vários destinatários?

**Multicast:** o remetente manda para um **endereço IP de grupo**. A rede (e os clientes inscritos com `joinGroup` / `IP_ADD_MEMBERSHIP`) distribui. O servidor não precisa saber quem está ouvindo.

**WebSocket:** o servidor mantém uma **lista de conexões TCP abertas** (`getConnections()` no Java, `clientes_conectados` no Python). Ao receber uma mensagem, ele faz um loop e envia para cada cliente conectado. Cada destinatário é uma conexão individual.

### 3. Por que WebSocket é melhor que TCP cru para o mural?

No TCP da Parte A, o servidor atende **um** cliente por vez e o protocolo é texto livre sem broadcast.

No mural, vários alunos ficam conectados **ao mesmo tempo** e qualquer um pode publicar um aviso que todos veem na hora. O WebSocket já traz o modelo de conexões simultâneas, framing de mensagens e o handshake via HTTP (útil atrás de proxies e firewalls). TCP cru exigiria implementar tudo isso manualmente.
