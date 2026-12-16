import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import Handler


def test_send_json_ignores_disconnect_while_flushing_headers():
    def disconnect():
        raise ConnectionAbortedError()

    handler = SimpleNamespace(
        send_response=lambda code: None,
        send_header=lambda key, value: None,
        end_headers=disconnect,
        wfile=None,
    )

    Handler.send_json(handler, {"error": "request failed"}, 500)
