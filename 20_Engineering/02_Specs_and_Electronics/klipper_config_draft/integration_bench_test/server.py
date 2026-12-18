"""Fold Mix R4.0 local integration bench UI server & Moonraker proxy (stdlib only)."""

import argparse
from datetime import datetime
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import socket
import subprocess
import threading
import time
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
STUDIO_DIR = BASE_DIR.parent.parent / "foldmix_web_ui"
STATIC_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/wizard_data.js": ("wizard_data.js", "application/javascript; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
    "/calibrate": ("calibrate.html", "text/html; charset=utf-8"),
    "/calibrate.html": ("calibrate.html", "text/html; charset=utf-8"),
    "/calibrate.css": ("calibrate.css", "text/css; charset=utf-8"),
    "/calibrate_math.js": ("calibrate_math.js", "application/javascript; charset=utf-8"),
    "/calibrate.js": ("calibrate.js", "application/javascript; charset=utf-8"),
}
STUDIO_FILES = {
    "/studio/": ("index.html", "text/html; charset=utf-8"),
    "/studio/index.html": ("index.html", "text/html; charset=utf-8"),
    "/studio/style.css": ("style.css", "text/css; charset=utf-8"),
    "/studio/app.js": ("app.js", "application/javascript; charset=utf-8"),
}
DIRECT_PROXY_PREFIXES = ("/printer/", "/server/", "/machine/")
CONFIG = {"cb1_ip": "10.171.83.1", "cb1_port": 7125, "bind_ip": ""}
GCODE_LOCK = threading.Lock()
RECOVER_LOCK = threading.Lock()
NON_BLOCKING_GCODES = {
    "M84", "INT_OFF", "QUERY_ENDSTOPS", "INT_STATUS", "M112", "TURN_OFF_HEATERS",
    "M104", "M140", "M106", "M107", "SET_GCODE_OFFSET", "SET_FAN_SPEED", "M115", "FOLDMIX_STATUS",
}


def resolve_bind_ip(cb1_ip: str) -> str:
    """Find a local IPv4 matching the CB1 /24 subnet to bypass Mihomo TUN routing."""
    parts = cb1_ip.strip().split(".")
    if len(parts) != 4:
        return ""
    prefix = ".".join(parts[:3]) + "."
    candidates = []
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip.startswith(prefix) and ip != cb1_ip:
                candidates.append(ip)
    except OSError:
        pass
    if not candidates:
        try:
            out = subprocess.check_output(["ipconfig"], encoding="mbcs", errors="ignore")
            for m in re.finditer(rf"\b({re.escape(prefix)}\d{{1,3}})\b", out):
                ip = m.group(1)
                if ip != cb1_ip and not ip.endswith(".255") and ip not in candidates:
                    candidates.append(ip)
        except OSError:
            pass
    return candidates[0] if candidates else ""


def is_valid_ipv4(text: str) -> bool:
    return bool(re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}", text.strip()))


def _request_timeout(method: str, target_path: str, is_motion: bool) -> float:
    """Choose a per-endpoint timeout so long homing never times out at 15s."""
    if is_motion:
        return 90.0
    if method == "POST":
        if target_path.startswith(("/printer/firmware_restart", "/printer/restart")):
            return 8.0
        if target_path.startswith("/machine/services/restart"):
            return 25.0
        if target_path.startswith("/server/files/upload"):
            return 30.0
        if target_path.startswith("/printer/print/start"):
            return 15.0
        if target_path.startswith("/printer/emergency_stop"):
            return 5.0
    return 6.0


def _open_cb1_connection(timeout: float) -> http.client.HTTPConnection:
    """Open TCP connection before sending any HTTP bytes; retry route bind only on connect()."""
    cb1_ip = CONFIG["cb1_ip"]
    cb1_port = int(CONFIG["cb1_port"])
    bind_ip = CONFIG["bind_ip"]
    last_err: OSError | None = None

    attempts = [(bind_ip, 0)] if bind_ip else [None]
    for src in attempts:
        conn = http.client.HTTPConnection(cb1_ip, cb1_port, timeout=timeout, source_address=src)
        try:
            conn.connect()
            return conn
        except OSError as exc:
            last_err = exc
            conn.close()

    # Refresh bind_ip once if Windows WLAN reconnected; fall back to default route only during TCP handshake
    new_bind = resolve_bind_ip(cb1_ip)
    if new_bind and new_bind != bind_ip:
        CONFIG["bind_ip"] = new_bind
    for src in ([(new_bind, 0), None] if new_bind and new_bind != bind_ip else [None]):
        conn = http.client.HTTPConnection(cb1_ip, cb1_port, timeout=timeout, source_address=src)
        try:
            conn.connect()
            return conn
        except OSError as exc:
            last_err = exc
            conn.close()

    raise OSError(f"TCP connect to {cb1_ip}:{cb1_port} failed: {last_err}")


def _cb1_json(method: str, path: str, timeout: float = 6.0) -> tuple[int, dict]:
    """Send a single Moonraker request without duplicating POSTs after bytes leave."""
    conn = _open_cb1_connection(timeout)
    try:
        conn.request(method, path)
        resp = conn.getresponse()
        raw = resp.read().decode("utf-8", errors="replace")
        try:
            data = json.loads(raw) if raw else {}
        except Exception:
            data = {"raw": raw}
        return resp.status, data
    finally:
        conn.close()


def _wait_states(targets: set[str], max_sec: float) -> tuple[str, str]:
    deadline = time.monotonic() + max_sec
    last_state, last_msg = "unknown", ""
    while time.monotonic() < deadline:
        try:
            sc, body = _cb1_json("GET", "/printer/info", timeout=3.0)
            if sc == 200:
                res = body.get("result", {})
                last_state = str(res.get("state", "unknown"))
                last_msg = str(res.get("state_message", "")).splitlines()[0] if res.get("state_message") else ""
                if last_state in targets:
                    return last_state, last_msg
        except Exception as exc:
            last_msg = str(exc)
        time.sleep(1.0)
    return last_state, last_msg


def _write_json_report(prefix: str, payload: object) -> dict:
    """Persist latest + timestamped JSON snapshot inside BASE_DIR."""
    formatted = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    latest_name = f"{prefix}_latest.json"
    archive_name = f"{prefix}_{stamp}.json"
    (BASE_DIR / latest_name).write_text(formatted, encoding="utf-8", newline="\n")
    (BASE_DIR / archive_name).write_text(formatted, encoding="utf-8", newline="\n")
    return {
        "ok": True,
        "latest": latest_name,
        "archive": archive_name,
        "saved_at": datetime.now().isoformat(timespec="seconds"),
    }


def _handle_recover() -> tuple[int, dict]:
    """Two-phase recovery: fast firmware_restart, then klipper service restart + firmware_restart."""
    if not RECOVER_LOCK.acquire(blocking=False):
        return 429, {"ok": False, "error": "正在执行恢复启动，请勿重复点击"}
    try:
        # Phase 1: fast FIRMWARE_RESTART (returns cleanly in <= 6s if Klipper mutex isn't wedged)
        try:
            sc, _ = _cb1_json("POST", "/printer/firmware_restart", timeout=6.0)
            if sc == 200:
                st, _ = _wait_states({"ready"}, 10.0)
                if st == "ready":
                    return 200, {"ok": True, "state": "ready", "method": "firmware_restart"}
        except Exception:
            pass

        # Phase 2: restart klipper systemd service to clear wedged G-code mutex
        sc, body = _cb1_json("POST", "/machine/services/restart?service=klipper", timeout=20.0)
        if sc >= 400:
            return 502, {"ok": False, "state": "error", "error": f"重启 Klipper 服务失败 ({sc}): {body}"}

        st, msg = _wait_states({"ready", "error", "shutdown"}, 15.0)
        if st == "ready":
            return 200, {"ok": True, "state": "ready", "method": "service_restart"}

        # M8P MCU held shutdown across host restart: one FIRMWARE_RESTART now clears it
        if st in {"error", "shutdown"}:
            fsc, fbody = _cb1_json("POST", "/printer/firmware_restart", timeout=10.0)
            if fsc >= 400:
                return 502, {"ok": False, "state": st, "error": f"固件复位失败 ({fsc}): {fbody}"}
            st, msg = _wait_states({"ready"}, 15.0)
            if st == "ready":
                return 200, {"ok": True, "state": "ready", "method": "service_restart+firmware_restart"}

        return 502, {"ok": False, "state": st, "error": f"恢复未就绪 ({st}): {msg}"}
    finally:
        RECOVER_LOCK.release()


class BenchHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args) -> None:
        return

    def _send_bytes(self, status: int, content_type: str, data: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status: int, obj: object) -> None:
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send_bytes(status, "application/json; charset=utf-8", raw)

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length") or "0")
        return self.rfile.read(length) if length > 0 else b""

    def _is_motion_gcode(self, parsed, body: bytes | None) -> bool:
        if not parsed.path.startswith(("/moonraker/printer/gcode/script", "/printer/gcode/script")):
            return False
        script = parse_qs(parsed.query).get("script", [""])[0]
        if not script and body:
            try:
                script = str(json.loads(body.decode("utf-8")).get("script", ""))
            except Exception:
                script = ""
        lines = [ln.strip().upper() for ln in script.splitlines() if ln.strip()]
        return bool(lines) and not all(ln.split()[0] in NON_BLOCKING_GCODES for ln in lines)

    def _proxy_moonraker(self, method: str) -> None:
        parsed = urlparse(self.path)
        target_path = (parsed.path[len("/moonraker"):] or "/") if parsed.path.startswith("/moonraker/") else parsed.path
        if parsed.query:
            target_path = f"{target_path}?{parsed.query}"
        body = self._read_body() if method == "POST" else None
        headers = {}
        if body is not None:
            headers["Content-Type"] = self.headers.get("Content-Type") or "application/json"
            headers["Content-Length"] = str(len(body))

        is_motion = method == "POST" and self._is_motion_gcode(parsed, body)
        lock_taken = False
        if is_motion:
            if RECOVER_LOCK.locked():
                self._send_json(409, {"error": "主板正在恢复启动，已拦截运动指令"})
                return
            if not GCODE_LOCK.acquire(blocking=False):
                self._send_json(429, {"error": "上一条动作仍在执行，已拦截防止指令堆积"})
                return
            lock_taken = True

        timeout = _request_timeout(method, target_path, is_motion)
        conn = None
        try:
            try:
                conn = _open_cb1_connection(timeout)
            except OSError as exc:
                self._send_json(502, {"error": f"CB1 Moonraker unreachable ({CONFIG['cb1_ip']}:{CONFIG['cb1_port']}): {exc}"})
                return

            # Send EXACTLY ONCE; never retry after request() to avoid duplicate motion/G28
            try:
                conn.request(method, target_path, body=body, headers=headers)
                resp = conn.getresponse()
                data = resp.read()
                ctype = resp.getheader("Content-Type") or "application/json; charset=utf-8"
                self._send_bytes(resp.status, ctype, data)
            except (TimeoutError, socket.timeout):
                self._send_json(504, {"error": f"CB1 响应超时（{int(timeout)}s），已停止重试以防重复下发指令，请先看清机器是否仍在动作"})
            except (OSError, http.client.HTTPException) as exc:
                self._send_json(502, {"error": f"CB1 通信中断（未重试）：{exc}"})
        finally:
            if conn is not None:
                conn.close()
            if lock_taken:
                GCODE_LOCK.release()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/favicon.ico":
            self._send_bytes(204, "image/x-icon", b"")
            return
        if parsed.path == "/studio":
            self.send_response(302)
            self.send_header("Location", "/studio/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if parsed.path in STUDIO_FILES:
            fname, ctype = STUDIO_FILES[parsed.path]
            fpath = STUDIO_DIR / fname
            if not fpath.is_file():
                self._send_json(404, {"error": f"Missing studio file: {fname}"})
                return
            self._send_bytes(200, ctype, fpath.read_bytes())
            return
        if parsed.path in STATIC_FILES:
            fname, ctype = STATIC_FILES[parsed.path]
            fpath = BASE_DIR / fname
            if not fpath.is_file():
                self._send_json(404, {"error": f"Missing static file: {fname}"})
                return
            self._send_bytes(200, ctype, fpath.read_bytes())
            return
        if parsed.path == "/api/config":
            self._send_json(200, CONFIG)
            return
        if parsed.path.startswith("/moonraker/") or parsed.path.startswith(DIRECT_PROXY_PREFIXES):
            self._proxy_moonraker("GET")
            return
        self._send_json(404, {"error": "Not found"})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/config":
            try:
                payload = json.loads(self._read_body().decode("utf-8"))
                ip = str(payload.get("cb1_ip", "")).strip()
                port = int(payload.get("cb1_port", 7125))
                if not is_valid_ipv4(ip) or not (1 <= port <= 65535):
                    raise ValueError("Invalid cb1_ip or cb1_port")
                CONFIG["cb1_ip"] = ip
                CONFIG["cb1_port"] = port
                CONFIG["bind_ip"] = resolve_bind_ip(ip)
                self._send_json(200, CONFIG)
            except Exception as exc:
                self._send_json(400, {"error": str(exc)})
            return
        if parsed.path == "/api/recover":
            status, res = _handle_recover()
            self._send_json(status, res)
            return
        if parsed.path in ("/api/save_report", "/api/save_calibration"):
            try:
                payload = json.loads(self._read_body().decode("utf-8"))
                prefix = "FoldMix_床面四角标定" if parsed.path == "/api/save_calibration" else "FoldMix_总测验向结果"
                self._send_json(200, _write_json_report(prefix, payload))
            except Exception as exc:
                self._send_json(400, {"error": str(exc)})
            return
        if parsed.path.startswith("/moonraker/") or parsed.path.startswith(DIRECT_PROXY_PREFIXES):
            self._proxy_moonraker("POST")
            return
        self._send_json(404, {"error": "Not found"})


def main() -> None:
    parser = argparse.ArgumentParser(description="Fold Mix R4.0 integration bench UI server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--cb1-ip", default="10.171.83.1")
    parser.add_argument("--cb1-port", type=int, default=7125)
    args = parser.parse_args()

    CONFIG["cb1_ip"] = args.cb1_ip
    CONFIG["cb1_port"] = args.cb1_port
    CONFIG["bind_ip"] = resolve_bind_ip(args.cb1_ip)

    server = ThreadingHTTPServer((args.host, args.port), BenchHandler)
    print(f"FoldMix Integration UI running at http://{args.host}:{args.port}/ -> CB1 {args.cb1_ip}:{args.cb1_port} (bind={CONFIG['bind_ip'] or 'default'})", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
