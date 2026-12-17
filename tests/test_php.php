<?php
require __DIR__ . '/../php/SmmPanel.php';

function check(bool $ok, string $what): void { if (!$ok) { fwrite(STDERR, "failed: $what\n"); exit(1); } }
function fails(callable $call, string $text): void
{
    try { $call(); } catch (PanelError $e) { check(strpos($e->getMessage(), $text) !== false, $e->getMessage()); return; }
    check(false, "expected an error with $text");
}

$base = $argv[1] ?? 'http://127.0.0.1:8099';
$p = new SmmPanel("$base/api/v2", 'test');
check(count($p->services()) === 2, 'services');
$order = $p->add(1, 'https://example.com/post', 1000);
check($p->status($order)['status'] === 'In progress', 'status');
$second = $p->add(2, 'https://example.com/video', null, ['comments' => "a\nb\nc\nd\ne"]);
check(count($p->status($order, $second)) === 2, 'status of two');
check($p->refill($order) === '1', 'refill');
check($p->cancel($order)[0]['cancel'] === 1, 'cancel');
fails(fn() => $p->add(1, 'x', 1), 'Quantity');
fails(fn() => (new SmmPanel("$base/api/v2", 'wrong'))->balance(), 'Invalid API key');
fails(fn() => (new SmmPanel("$base/old/api/v2", 'test'))->balance(), 'redirects');
echo "php ok\n";
