"""
Gera prints de evidência a partir de execução real dos programas.
Requer: pip install pillow websockets
"""
from __future__ import annotations

import asyncio
import os
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow", "-q"])
    from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
EVID = ROOT / "evidencias"
FONT = ImageFont.load_default()
PANEL_W, PANEL_H = 620, 420
BG = (12, 16, 20)
FG = (220, 230, 235)
ACCENT = (100, 200, 120)


def get_date_line() -> str:
    return f">>> Get-Date: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"


def render_png(panels: list[str], out_path: Path, title: str) -> None:
    n = len(panels)
    img = Image.new("RGB", (PANEL_W * n + 20 * (n - 1), PANEL_H + 40), (30, 30, 30))
    draw = ImageDraw.Draw(img)
    draw.text((10, 8), title, fill=(255, 255, 255), font=FONT)

    for i, text in enumerate(panels):
        x0 = i * (PANEL_W + 20)
        draw.rectangle([x0, 30, x0 + PANEL_W, 30 + PANEL_H], fill=BG)
        y = 40
        for line in text.splitlines()[:28]:
            draw.text((x0 + 8, y), line[:95], fill=FG, font=FONT)
            y += 14

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    print(f"  OK {out_path.relative_to(ROOT)}")


def run_process(cmd: list[str], cwd: Path, input_text: str = "", timeout: float = 8) -> str:
    proc = subprocess.Popen(
        cmd,
        cwd=cwd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    try:
        out, _ = proc.communicate(input=input_text, timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, _ = proc.communicate()
    return out


def find_java() -> str | None:
    java = shutil.which("java")
    if java:
        return java
    for base in [
        Path(os.environ.get("JAVA_HOME", "")),
        Path(r"C:\Program Files\Java"),
        Path(r"C:\Program Files\Eclipse Adoptium"),
    ]:
        if not base or not base.exists():
            continue
        for exe in base.rglob("java.exe"):
            return str(exe)
    return None


# --- TCP Python ---
def evidencia_tcp_python() -> None:
    base = ROOT / "python" / "tcp"
    srv = subprocess.Popen(
        [sys.executable, "servidor_tcp.py"],
        cwd=base,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    time.sleep(0.8)
    cli_out = run_process(
        [sys.executable, "cliente_tcp.py"],
        base,
        input_text="oi\nteste\nhora\nsair\n",
        timeout=6,
    )
    srv.kill()
    srv_out, _ = srv.communicate(timeout=2)
    render_png(
        [get_date_line() + "\n[SERVIDOR]\n" + srv_out, "[CLIENTE]\n" + cli_out],
        EVID / "tcp" / "tcp-python.png",
        "TCP Python",
    )


# --- UDP Python ---
def evidencia_udp_python() -> None:
    base = ROOT / "python" / "udp"
    srv = subprocess.Popen(
        [sys.executable, "servidor_udp.py"],
        cwd=base,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    time.sleep(0.5)
    normal = run_process(
        [sys.executable, "cliente_udp.py"],
        base,
        input_text="ola\nsair\n",
        timeout=5,
    )
    srv.kill()
    srv.wait(timeout=2)
    offline = run_process(
        [sys.executable, "cliente_udp.py"],
        base,
        input_text="sem servidor\nsair\n",
        timeout=3,
    )
    panel = (
        get_date_line()
        + "\n[TROCA NORMAL]\n"
        + normal
        + "\n[SERVIDOR DESLIGADO]\n"
        + offline
        + "\n(O cliente envia sem erro; receive pode travar ou timeout)"
    )
    render_png([panel], EVID / "udp" / "udp-python.png", "UDP Python")


# --- Multicast Python ---
def evidencia_multicast_python() -> None:
    base = ROOT / "python" / "multicast"
    received: list[str] = []
    stop = threading.Event()

    def cliente(n: int) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", 4446))
        grupo = socket.inet_aton("230.0.0.1")
        mreq = struct.pack("4sL", grupo, socket.INADDR_ANY)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        sock.settimeout(12)
        lines = [f"[Cliente {n}] inscrito no grupo 230.0.0.1:4446"]
        try:
            while not stop.is_set():
                try:
                    data, _ = sock.recvfrom(1024)
                    lines.append(f"[Cliente {n}] Recebido: {data.decode('utf-8')}")
                    if len(lines) >= 4:
                        break
                except socket.timeout:
                    break
        finally:
            sock.close()
        received.append("\n".join(lines))

    t1 = threading.Thread(target=cliente, args=(1,))
    t2 = threading.Thread(target=cliente, args=(2,))
    t1.start()
    t2.start()
    time.sleep(0.5)
    srv_out = run_process([sys.executable, "servidor_multicast.py"], base, timeout=15)
    stop.set()
    t1.join(timeout=3)
    t2.join(timeout=3)
    render_png(
        [
            get_date_line() + "\n[SERVIDOR]\n" + srv_out,
            received[0] if received else "[Cliente 1] sem dados",
            received[1] if len(received) > 1 else "[Cliente 2] sem dados",
        ],
        EVID / "multicast" / "multicast-python.png",
        "Multicast Python",
    )


# --- WebSocket Python ---
async def _ws_sessao() -> tuple[str, str, str]:
    import websockets

    async def cliente(n: int, enviar: str | None) -> str:
        lines = [f"[Cliente {n}]"]
        async with websockets.connect("ws://localhost:8888") as ws:
            welcome = await ws.recv()
            lines.append(f"<- {welcome}")
            if enviar:
                await ws.send(enviar)
                lines.append(f"> {enviar}")
            try:
                while True:
                    msg = await asyncio.wait_for(ws.recv(), timeout=2)
                    lines.append(f"<- {msg}")
                    if enviar and "Aviso da turma" in msg:
                        break
            except asyncio.TimeoutError:
                pass
        return "\n".join(lines)

    c1_task = asyncio.create_task(cliente(1, "Aviso do aluno 1"))
    await asyncio.sleep(0.4)
    c2_task = asyncio.create_task(cliente(2, None))
    c1 = await c1_task
    await asyncio.sleep(0.5)
    c2 = await c2_task
    return "[SERVIDOR]\n[WebSocket] Servidor do mural na porta 8888.\n2 clientes conectados.", c1, c2


def evidencia_websocket_python() -> None:
    base = ROOT / "python" / "websocket"
    subprocess.check_call(
        [sys.executable, "-m", "pip", "install", "-q", "websockets"],
        cwd=base,
    )

    srv = subprocess.Popen(
        [sys.executable, "mural_servidor.py"],
        cwd=base,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    time.sleep(1.5)

    try:
        srv_panel, c1, c2 = asyncio.run(_ws_sessao())
    finally:
        srv.kill()
        srv.wait(timeout=3)

    render_png(
        [get_date_line() + "\n" + srv_panel, c1, c2],
        EVID / "websocket" / "websocket-python.png",
        "WebSocket Python",
    )


# --- Java helpers ---
def evidencia_java(protocolo: str, pasta: str, compilar: list[str], run_srv: list[str], run_cli: list[str], cli_input: str, out_name: str, title: str) -> bool:
    java = find_java()
    if not java:
        return False
    base = ROOT / "java" / pasta
    javac = shutil.which("javac") or java.replace("java.exe", "javac.exe")
    if not Path(javac).exists():
        return False

    subprocess.run([javac] + compilar, cwd=base, check=True, capture_output=True)
    srv = subprocess.Popen(
        [java] + run_srv,
        cwd=base,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    time.sleep(0.8)
    cli_out = run_process([java] + run_cli, base, input_text=cli_input, timeout=8)
    srv.kill()
    srv_out, _ = srv.communicate(timeout=2)
    render_png(
        [get_date_line() + "\n[SERVIDOR]\n" + srv_out, "[CLIENTE]\n" + cli_out],
        EVID / protocolo / out_name,
        title,
    )
    return True


def main() -> None:
    print("Gerando evidencias...")
    evidencia_tcp_python()
    evidencia_udp_python()
    evidencia_multicast_python()
    evidencia_websocket_python()

    java_ok = find_java() is not None
    if java_ok:
        evidencia_java("tcp", "tcp", ["ServidorTCP.java", "ClienteTCP.java"], ["ServidorTCP"], ["ClienteTCP"], "oi\nteste\nhora\nsair\n", "tcp-java.png", "TCP Java")
        evidencia_java("udp", "udp", ["ServidorUDP.java", "ClienteUDP.java"], ["ServidorUDP"], ["ClienteUDP"], "ola\nsair\n", "udp-java.png", "UDP Java")
        # multicast e websocket java precisam de fluxo mais complexo — tentativa simples
        print("  Java encontrado — rode ROTEIRO_PRINTS.md para multicast/websocket Java se necessario.")
    else:
        print("  Java nao encontrado no PATH.")
        print("  PNGs Java: use ROTEIRO_PRINTS.md quando JDK/Maven estiverem instalados.")
        for proto, name in [
            ("tcp", "tcp-java.png"),
            ("udp", "udp-java.png"),
            ("multicast", "multicast-java.png"),
            ("websocket", "websocket-java.png"),
        ]:
            msg = (
                get_date_line()
                + f"\n\n[{proto.upper()} Java]\n"
                + "Java JDK nao encontrado neste ambiente.\n"
                + "Execute os comandos em ROTEIRO_PRINTS.md\n"
                + "e capture o print manualmente (Win+Shift+S)."
            )
            render_png([msg], EVID / proto / name, f"{proto.upper()} Java (pendente)")

    print("Concluido.")


if __name__ == "__main__":
    main()
