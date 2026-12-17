"""Client for the common SMM panel API (v2). Standard library only, Python 3.9+."""
import json
import urllib.error
import urllib.parse
import urllib.request


class PanelError(Exception):
    """The panel answered with an error, or with something that is not the API."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    # Following a 301 turns the POST into a GET and drops the key and the order.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise PanelError(f"the API URL redirects to {newurl}; use that address instead")


class SmmPanel:
    def __init__(self, url, key, timeout=30):
        self.url, self.key, self.timeout = url, key, timeout
        self._open = urllib.request.build_opener(_NoRedirect).open

    def call(self, action, **params):
        fields = {"key": self.key, "action": action, **{k: v for k, v in params.items() if v is not None}}
        req = urllib.request.Request(
            self.url,
            data=urllib.parse.urlencode(fields).encode(),
            headers={"User-Agent": "smm-panel-api-client", "Accept": "application/json"},
        )
        try:
            with self._open(req, timeout=self.timeout) as r:
                body = r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if not body.lstrip().startswith(("{", "[")):
                raise PanelError(f"HTTP {e.code}") from None
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            raise PanelError("the answer is not JSON: wrong URL, or a bot check in front of the API") from None
        if isinstance(data, dict) and data.get("error"):
            raise PanelError(str(data["error"]))
        return data

    def services(self):
        return self.call("services")

    def balance(self):
        return self.call("balance")

    def add(self, service, link, quantity=None, **extra):
        """Place an order and return its id. Never retry this blindly: see the README."""
        return self.call("add", service=service, link=link, quantity=quantity, **extra)["order"]

    def status(self, *orders):
        if len(orders) == 1:
            return self.call("status", order=orders[0])
        return self.call("status", orders=",".join(map(str, orders)))

    def refill(self, order):
        return self.call("refill", order=order)["refill"]

    def refill_status(self, refill):
        return self.call("refill_status", refill=refill)["status"]

    def cancel(self, *orders):
        return self.call("cancel", orders=",".join(map(str, orders)))
