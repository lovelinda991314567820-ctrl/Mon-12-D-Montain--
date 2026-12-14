// 流程控制:開局、送出動作、同步權威狀態
import * as api from './api.js';
import { draw, setupDialog, closeSetup, showError } from './ui.js';
let S = null, busy = false, logs = [];
const qs = new URLSearchParams(location.search);   // 測試用:?seed=3&dice=3,4 (正式遊玩不帶參數)
const render = () => S && draw(S, busy, logs);

async function act(body) {
  if (busy || !S) return; busy = true; render();
  const [ok, j] = await api.action({ ...body, ver: S.ver });
  if (ok) { showError(''); for (const e of j.events) logs.unshift(e.msg); logs = logs.slice(0, 40); } else showError(j.error || '操作失敗');
  if (j.state) S = j.state; busy = false; render();
}
async function start(names) {
  const body = { names }; if (qs.get('seed')) { body.test = true; body.seed = +qs.get('seed'); } if (qs.get('dice')) { body.test = true; body.dice = qs.get('dice').split(',').map(Number); }
  const [ok, j] = await api.newGame(body);
  if (!ok) { showError(j.error); return; }
  S = j.state; logs = j.events.map(e => e.msg).reverse(); closeSetup(); showError(''); render();
}
document.getElementById('ph').addEventListener('click', e => {
  const b = e.target.closest('[data-a]'); if (!b) return; const a = b.dataset.a;
  if (a === 'restart') { S = null; setupDialog(start); }
  else if (a === 'answer') act({ type: 'answer', choice: b.dataset.c });
  else if (a === 'lock') act({ type: 'lock', yes: b.dataset.y === '1' });
  else if (a === 'swap') act({ type: 'swap', target: +b.dataset.t });
  else act({ type: a });
});
setupDialog(start);
