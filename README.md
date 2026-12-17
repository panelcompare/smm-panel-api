# SMM panel API (v2): reference, clients and a mock server

Most SMM panels answer the same API, known as **v2**: one URL, one key, seven actions, form-encoded `POST` in and JSON
out. This repository documents it without tying you to one panel, with small clients for **Python, Node.js and PHP**
and a mock panel, so you can test an integration without spending money.

Why one client covers so many sites: in [PanelCompare's world census](https://panelcompare.com/census) of
17 December 2026, 2,591 of the 3,151 panels with known software ran the same platform, Perfect Panel, and 2,806 live
panels advertised a reseller API.

## Quick start

```bash
python mock/server.py          # fake panel on http://127.0.0.1:8099/api/v2, key: test
```

```python
from smm_panel import SmmPanel

panel = SmmPanel("http://127.0.0.1:8099/api/v2", "test")
print(panel.balance())                                       # {'balance': '100.00000', 'currency': 'USD'}
order = panel.add(1, "https://example.com/post", 1000)
print(panel.status(order)["status"])                         # In progress
```

```js
import { SmmPanel } from './node/smm-panel.mjs';
const panel = new SmmPanel('http://127.0.0.1:8099/api/v2', 'test');
console.log(await panel.services());
```

```php
require 'php/SmmPanel.php';
$panel = new SmmPanel('http://127.0.0.1:8099/api/v2', 'test');
print_r($panel->balance());
```

The same call with curl:

```bash
curl -d "key=test" -d "action=balance" http://127.0.0.1:8099/api/v2
```

For a real panel, use the URL and key from its API or account page. The URL usually looks like `https://<panel>/api/v2`.

## Actions

| Action | Parameters | Answer |
|---|---|---|
| `services` | none | List of `service`, `name`, `type`, `category`, `rate`, `min`, `max`, `refill`, `cancel` |
| `balance` | none | `balance`, `currency` |
| `add` | `service`, `link`, `quantity`; extra fields depend on `type` | `order` |
| `status` | `order`, or `orders` (comma-separated) | `charge`, `start_count`, `status`, `remains`, `currency` |
| `refill` | `order`, or `orders` | `refill` id |
| `refill_status` | `refill`, or `refills` | `status` |
| `cancel` | `orders` | One entry per order with `cancel` or an `error` |

Every request also carries `key` and `action`. `rate` is the price **per 1,000 units**, in the currency of your account.

Extra fields for `add`: `comments` (one per line) for custom comments, `runs` and `interval` for drip-feed. Panels can add
their own types, so read `type` in the services list before you send an order.

## Things that go wrong in practice

1. **Errors arrive with HTTP 200.** Look for an `error` field in the body. The status code tells you nothing.
2. **A redirect loses your order.** If the panel moved from `example.com` to `www.example.com` with a 301, most HTTP
   libraries repeat the request as a `GET` without the key. These clients stop and show you the new address.
3. **Do not retry `add` on a timeout.** The order may have been placed, and the API has no idempotency key. Check your
   balance or the order list on the site first.
4. **Numbers are strings.** `rate`, `min`, `max` and `balance` usually arrive as text. Use decimals, not floats, for money.
5. **The currency is not always USD.** In the census, 38% of the readable price lists were in another currency. Compare
   only after you convert.
6. **HTML instead of JSON** means a wrong URL or a bot check in front of the API. Ask the panel to allow your server.
7. **Service ids change meaning.** A panel can rename, reprice or remove a service. Refresh the list daily and stop
   selling an id whose name or rate moved.
8. **Keep the key on your server.** Anyone who has it can spend your balance.

To check whether a panel's API answers, there is a free [panel API tester](https://panelcompare.com/tools/panel-api-tester).

## Tests

```bash
python mock/server.py &
python tests/test_python.py && node tests/test_node.mjs && php tests/test_php.php
```

## Before you build on it

Selling engagement breaks the rules of most social platforms, and in some countries selling fake indicators of influence
is illegal. Check what applies to you.

PanelCompare, which maintains this repository, is a commercial comparison site for SMM panels. It sells advertising and
has ties with some panels. No panel is recommended here.

## Related open data

- [smm-panel-census](https://github.com/panelcompare/smm-panel-census): every SMM panel found on the public web
- [smm-panel-price-index](https://github.com/panelcompare/smm-panel-price-index): daily price per 1,000 for 180+ services
- [Free price API, no key](https://panelcompare.com/api-docs): what each service costs across panels
- [MCP server](https://github.com/panelcompare/panelcompare-mcp): the same data for AI assistants

MIT licence.
