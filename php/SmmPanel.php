<?php
// Client for the common SMM panel API (v2). Needs ext-curl, PHP 7.4+.
class PanelError extends RuntimeException {}

class SmmPanel
{
    private string $url;
    private string $key;
    private int $timeout;

    public function __construct(string $url, string $key, int $timeout = 30)
    {
        $this->url = $url;
        $this->key = $key;
        $this->timeout = $timeout;
    }

    public function call(string $action, array $params = []): array
    {
        $fields = ['key' => $this->key, 'action' => $action] + array_filter($params, fn($v) => $v !== null);
        $ch = curl_init($this->url);
        curl_setopt_array($ch, [
            CURLOPT_POST => true,
            CURLOPT_POSTFIELDS => http_build_query($fields),
            CURLOPT_RETURNTRANSFER => true,
            // Following a 301 turns the POST into a GET and drops the key and the order.
            CURLOPT_FOLLOWLOCATION => false,
            CURLOPT_TIMEOUT => $this->timeout,
            CURLOPT_HTTPHEADER => ['Accept: application/json', 'User-Agent: smm-panel-api-client'],
        ]);
        $body = curl_exec($ch);
        $error = curl_error($ch);
        $code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
        $location = curl_getinfo($ch, CURLINFO_REDIRECT_URL);
        if ($body === false) {
            throw new PanelError($error);
        }
        if ($code >= 300 && $code < 400) {
            throw new PanelError("the API URL redirects to $location; use that address instead");
        }
        $data = json_decode($body, true);
        if (!is_array($data)) {
            throw new PanelError("HTTP $code, not JSON: wrong URL, or a bot check in front of the API");
        }
        if (!empty($data['error'])) {
            throw new PanelError((string) $data['error']);
        }
        return $data;
    }

    public function services(): array { return $this->call('services'); }
    public function balance(): array { return $this->call('balance'); }

    /** Never retry this blindly: see the README. */
    public function add(int $service, string $link, ?int $quantity = null, array $extra = []): int
    {
        return (int) $this->call('add', ['service' => $service, 'link' => $link, 'quantity' => $quantity] + $extra)['order'];
    }

    public function status(int ...$orders): array
    {
        return $this->call('status', count($orders) === 1 ? ['order' => $orders[0]] : ['orders' => implode(',', $orders)]);
    }

    public function refill(int $order) { return $this->call('refill', ['order' => $order])['refill']; }
    public function refillStatus(int $refill): string { return $this->call('refill_status', ['refill' => $refill])['status']; }
    public function cancel(int ...$orders): array { return $this->call('cancel', ['orders' => implode(',', $orders)]); }
}
