import assert from 'node:assert/strict';
import { SmmPanel } from '../node/smm-panel.mjs';

const BASE = process.argv[2] ?? 'http://127.0.0.1:8099';
const p = new SmmPanel(`${BASE}/api/v2`, 'test');
assert.equal((await p.services()).length, 2);
const order = await p.add(1, 'https://example.com/post', 1000);
assert.equal((await p.status(order)).status, 'In progress');
const second = await p.add(2, 'https://example.com/video', undefined, { comments: 'a\nb\nc\nd\ne' });
assert.deepEqual(Object.keys(await p.status(order, second)), [String(order), String(second)]);
assert.equal(await p.refill(order), '1');
assert.equal((await p.cancel(order))[0].cancel, 1);
await assert.rejects(p.add(1, 'x', 1), /Quantity/);
await assert.rejects(new SmmPanel(`${BASE}/api/v2`, 'wrong').balance(), /Invalid API key/);
await assert.rejects(new SmmPanel(`${BASE}/old/api/v2`, 'test').balance(), /redirects/);
console.log('node ok');
