// Client for the common SMM panel API (v2). No dependencies, Node 18+.
export class PanelError extends Error {}

export class SmmPanel {
  constructor(url, key, { timeout = 30_000 } = {}) {
    Object.assign(this, { url, key, timeout });
  }

  async call(action, params = {}) {
    const body = new URLSearchParams({ key: this.key, action });
    for (const [k, v] of Object.entries(params)) if (v !== undefined && v !== null) body.set(k, String(v));
    const res = await fetch(this.url, {
      method: 'POST',
      body,
      // Following a 301 turns the POST into a GET and drops the key and the order.
      redirect: 'manual',
      signal: AbortSignal.timeout(this.timeout),
      headers: { Accept: 'application/json', 'User-Agent': 'smm-panel-api-client' },
    });
    if (res.status >= 300 && res.status < 400) {
      throw new PanelError(`the API URL redirects to ${res.headers.get('location')}; use that address instead`);
    }
    const text = await res.text();
    let data;
    try {
      data = JSON.parse(text);
    } catch {
      throw new PanelError(`HTTP ${res.status}, not JSON: wrong URL, or a bot check in front of the API`);
    }
    if (data && !Array.isArray(data) && data.error) throw new PanelError(String(data.error));
    return data;
  }

  services() { return this.call('services'); }
  balance() { return this.call('balance'); }
  // Never retry this blindly: see the README.
  async add(service, link, quantity, extra = {}) {
    return (await this.call('add', { service, link, quantity, ...extra })).order;
  }
  status(...orders) {
    return this.call('status', orders.length === 1 ? { order: orders[0] } : { orders: orders.join(',') });
  }
  async refill(order) { return (await this.call('refill', { order })).refill; }
  async refillStatus(refill) { return (await this.call('refill_status', { refill })).status; }
  cancel(...orders) { return this.call('cancel', { orders: orders.join(',') }); }
}
