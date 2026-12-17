"""A fake SMM panel for testing. Places no orders, costs nothing.

python mock/server.py [port]   ->  http://127.0.0.1:8099/api/v2   key: test
/old/api/v2 answers with a 301, like a panel that moved to another host name.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

SERVICES = [
    {"service": 1, "name": "Instagram Followers [Refill 30D]", "type": "Default", "category": "Instagram",
     "rate": "3.80", "min": "50", "max": "10000", "refill": True, "cancel": True},
    {"service": 2, "name": "YouTube Comments [Custom]", "type": "Custom Comments", "category": "YouTube",
     "rate": "6.70", "min": "5", "max": "500", "refill": False, "cancel": False},
]
state = {"balance": 100.0, "orders": {}}


def answer(f):
    if f.get("key") != "test":
        return {"error": "Invalid API key"}
    action = f.get("action")
    if action == "services":
        return SERVICES
    if action == "balance":
        return {"balance": f"{state['balance']:.5f}", "currency": "USD"}
    if action == "add":
        s = next((s for s in SERVICES if str(s["service"]) == f.get("service")), None)
        if not s:
            return {"error": "Incorrect service ID"}
        n = len(f["comments"].splitlines()) if "comments" in f else int(f.get("quantity") or 0)
        if not int(s["min"]) <= n <= int(s["max"]):
            return {"error": f"Quantity must be between {s['min']} and {s['max']}"}
        charge = float(s["rate"]) * n / 1000
        if charge > state["balance"]:
            return {"error": "Not enough funds on balance"}
        state["balance"] -= charge
        order = 1001 + len(state["orders"])
        state["orders"][str(order)] = {"charge": f"{charge:.5f}", "start_count": "120", "status": "In progress",
                                       "remains": str(n), "currency": "USD"}
        return {"order": order}
    if action == "status":
        if "orders" in f:
            return {o: state["orders"].get(o, {"error": "Incorrect order ID"}) for o in f["orders"].split(",")}
        return state["orders"].get(f.get("order"), {"error": "Incorrect order ID"})
    if action == "refill":
        return {"refill": "1"} if f.get("order") in state["orders"] else {"error": "Incorrect order ID"}
    if action == "refill_status":
        return {"status": "Completed"}
    if action == "cancel":
        out = []
        for o in f.get("orders", "").split(","):
            known = state["orders"].get(o)
            if known:
                known["status"] = "Canceled"
            out.append({"order": int(o), "cancel": 1 if known else {"error": "Incorrect order ID"}})
        return out
    return {"error": "Incorrect request"}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0)).decode()
        if self.path == "/old/api/v2":
            self.send_response(301)
            self.send_header("Location", "/api/v2")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        body = json.dumps(answer({k: v[0] for k, v in parse_qs(raw).items()})).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8099
    print(f"mock panel on http://127.0.0.1:{port}/api/v2, key: test", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
