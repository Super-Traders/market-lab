"""Telegram notifications for newly forming and triggered swing-radar stocks."""
import json
import os
import threading
import urllib.error
import urllib.request
from pathlib import Path

from sm import market as M

TOKEN_ENV = "8320677824:AAEXK281Pu764Oag4B_FGOpFoeCyzbsJD60"
CHAT_ENV = "-1004250358510"


STATE_FILE = M.DATA / "radar_telegram_state.json"
_LOCK = threading.Lock()
_STATUS = {"last_error": None}


def configured(environ=None):
    env = os.environ if environ is None else environ
    return bool(env.get(TOKEN_ENV, "").strip() and env.get(CHAT_ENV, "").strip())


def status():
    return {"configured": configured(), "last_error": _STATUS["last_error"]}


def send_message(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    body = json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Telegram request failed (HTTP {exc.code})") from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(f"Telegram request failed: {exc.reason if isinstance(exc, urllib.error.URLError) else exc}") from None
    if not result.get("ok"):
        raise RuntimeError(f"Telegram rejected the message: {result.get('description', 'unknown error')}")


def _format(event):
    stock = event["stock"]
    if event["kind"] == "FORMING":
        return (f"STOCK RADAR · SETUP READY\n{stock['sym']} · close ₹{stock['close']}\n"
                f"Trigger above ₹{stock['trigger']} · stop ₹{stock['stop']} · target ₹{stock['target']}\n"
                f"Market filter: {'ON' if stock.get('mkt_up') else 'OFF'}\nA setup is not an entry signal.")
    return (f"STOCK RADAR · TRIGGERED\n{stock['sym']} · signal at the latest close\n"
            f"Planned entry near ₹{stock['p_in']} · stop ₹{stock['stop']} · target ₹{stock['target']}\n"
            f"Market filter: {'ON' if stock.get('mkt_up') else 'OFF'}\nReview the setup before making any decision.")


def _save(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(state), encoding="utf-8")
    tmp.replace(path)


def process(live, log=print, path=STATE_FILE, sender=send_message, environ=None):
    """Alert on state transitions; persist pending deliveries and successful event IDs."""
    env = os.environ if environ is None else environ
    token, chat_id = env.get(TOKEN_ENV, "").strip(), env.get(CHAT_ENV, "").strip()
    enabled = bool(token and chat_id)
    try:
        with _LOCK:
            if path.exists():
                state = json.loads(path.read_text(encoding="utf-8"))
            else:
                state = {"initialized": False, "forming": [], "signals": [], "pending": [], "sent": []}

            forming = {x["sym"]: x for x in live.get("forming", [])}
            signals = {f"{x['sym']}:{int(x['t_in'])}": x for x in live.get("signals", [])}
            previous_forming = set(state.get("forming", []))
            previous_signals = set(state.get("signals", []))
            if state.get("initialized"):
                pending = state.setdefault("pending", [])
                if enabled:
                    for sym, stock in forming.items():
                        if sym not in previous_forming:
                            pending.append({"id": f"forming:{sym}:{int(live['time'])}", "kind": "FORMING", "stock": stock})
                    for signal_id, stock in signals.items():
                        if signal_id not in previous_signals:
                            pending.append({"id": f"signal:{signal_id}", "kind": "SIGNAL", "stock": stock})

            state["initialized"] = True
            state["forming"] = sorted(forming)
            state["signals"] = sorted(signals)
            _save(path, state)

            if enabled:
                sent = set(state.get("sent", []))
                pending = [event for event in state.get("pending", []) if event["id"] not in sent]
                for event in pending:
                    try:
                        sender(token, chat_id, _format(event))
                    except Exception as exc:
                        _STATUS["last_error"] = str(exc)
                        log(f"telegram alert error: {exc}")
                        break
                    sent.add(event["id"])
                    state["pending"] = [item for item in pending if item["id"] not in sent]
                    state["sent"] = sorted(sent)[-1000:]
                    _save(path, state)
                else:
                    _STATUS["last_error"] = None
            else:
                _STATUS["last_error"] = None
    except Exception as exc:
        _STATUS["last_error"] = str(exc)
        log(f"telegram alert state error: {exc}")
    return status()
