import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "python"))
from smm_panel import PanelError, SmmPanel  # noqa: E402

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8099"
p = SmmPanel(BASE + "/api/v2", "test")
assert len(p.services()) == 2
before = float(p.balance()["balance"])
order = p.add(1, "https://example.com/post", 1000)
assert p.status(order)["status"] == "In progress"
assert round(before - float(p.balance()["balance"]), 2) == 3.80
second = p.add(2, "https://example.com/video", comments="\n".join("abcde"))
assert set(p.status(order, second)) == {str(order), str(second)}
assert p.refill(order) == "1" and p.refill_status(1) == "Completed"
assert p.cancel(order)[0]["cancel"] == 1


def fails(call, text):
    try:
        call()
    except PanelError as e:
        assert text in str(e), e
    else:
        raise AssertionError(f"expected an error with {text!r}")


fails(lambda: p.add(1, "x", 1), "Quantity")
fails(lambda: SmmPanel(BASE + "/api/v2", "wrong").balance(), "Invalid API key")
fails(lambda: SmmPanel(BASE + "/old/api/v2", "test").balance(), "redirects")
print("python ok")
