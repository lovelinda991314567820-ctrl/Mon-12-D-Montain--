// 畫面繪製:棋盤、玩家列表、操作面板、設定視窗(只負責顯示,不含規則)
export const COL = ['#d94f4f', '#2f7fd9', '#e0a21a', '#8a4fd9'];
const ICON = { snake: '🐍', ladder: '🪜', event: '🎴' };
const $ = id => document.getElementById(id);
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const cellPos = n => { const r = Math.floor((n - 1) / 10), c = (n - 1) % 10; return [9 - r, r % 2 ? 9 - c : c]; };   // 蛇形編號:1 在左下,100 在左上
export const showError = t => { $('err').textContent = t || ''; };

export function draw(S, busy, logs) {
  const rv = Object.fromEntries(S.revealed.map(c => [c.pos, c]));
  let h = '';
  for (let n = 1; n <= S.goal; n++) {
    const [r, c] = cellPos(n), card = rv[n], here = S.players.map((p, i) => p.pos === n ? `<b style="background:${COL[i]}" title="${esc(p.name)}">${i + 1}</b>` : '').join('');
    h += `<div class="c ${n === 1 ? 'f' : ''} ${n === S.goal ? 'g' : ''} ${card ? card.kind : ''} ${S.players[S.cur].pos === n && S.phase !== 'over' ? 'cur' : ''}" style="grid-area:${r + 1}/${c + 1}" aria-label="第${n}格"><span>${n}${n === 1 ? '🏁' : n === S.goal ? '🏆' : ''}</span><span>${card ? ICON[card.kind] + (card.lock ? '🔒' : '') : ''}</span><span class="tk">${here}</span></div>`;
  }
  $('board').innerHTML = h;
  $('pl').innerHTML = S.players.map((p, i) => `<div class="pr ${i === S.cur && S.phase !== 'over' ? 'on' : ''}"><span class="dot" style="background:${COL[i]}">${i + 1}</span><b>${esc(p.name)}</b>　第 ${p.pos} 格<small>${p.skip ? '💣暫停中 ' : ''}${p.pending === 'double' ? '⏩雙倍待生效 ' : ''}${p.pending === 'retreat' ? '⏪後退待生效 ' : ''}🔒鎖定棋 ${p.locks_used}/${S.lock_quota}</small></div>`).join('');
  const d = busy ? 'disabled' : '', cp = S.players[S.cur]; let p = '';
  if (S.phase === 'answer') { const q = S.question; p = `<div>第 ${S.round} 輪｜【${esc(cp.name)}】作答，其他玩家請觀看</div><div class="q">📖 [${esc(q.category)}] ${esc(q.text)}</div>` + 'ABCD'.split('').map(k => `<button class="opt" data-a="answer" data-c="${k}" ${d}>${k}. ${esc(q.options[k])}</button>`).join(''); }
  else if (S.phase === 'roll') p = `<div>${esc(cp.name)} 答對了！</div><button data-a="roll" ${d}>🎲 擲骰子${S.mult > 1 ? '（x' + S.mult + '）' : ''}</button>`;
  else if (S.phase === 'lock') p = `<div>要放置鎖定棋嗎？鎖定後，本局只有你能使用這座梯子。</div><button data-a="lock" data-y="1" ${d}>🔒 放置鎖定棋</button><button class="g" data-a="lock" data-y="0" ${d}>不放置</button>`;
  else if (S.phase === 'swap') p = `<div>選一位玩家交換位置：</div>` + S.players.map((q, i) => i === S.cur ? '' : `<button data-a="swap" data-t="${i}" ${d}>${esc(q.name)}（第 ${q.pos} 格）</button>`).join('');
  else p = `<div class="q">🏆 優勝：${esc(S.players[S.winner].name)}</div><button data-a="restart">重新開局</button>`;
  $('ph').innerHTML = p;
  $('rv').innerHTML = S.revealed.length ? '<b>🃏 已翻開的功能卡（位置不變，可重複使用）</b>' + S.revealed.map(c => `<div>第 ${c.pos} 格：${esc(c.label)}${c.lock ? '　🔒' + esc(c.lock) + ' 鎖定' : ''}</div>`).join('') : '';
  $('lg').innerHTML = logs.map(l => `<div>${esc(l)}</div>`).join('');
}

export function setupDialog(onStart) {
  $('veil').hidden = false;
  $('vb').innerHTML = `<h2 style="margin:0">🎲 問答蛇梯王</h2><label>玩家人數（3～4 位）<select id="np"><option>3</option><option>4</option></select></label><div id="nm"></div><button id="go">開始遊戲</button>`;
  const fill = () => { $('nm').innerHTML = Array.from({ length: +$('np').value }, (_, i) => `<input maxlength="12" placeholder="玩家${i + 1}（可留空）">`).join(''); };
  $('np').onchange = fill; fill();
  $('go').onclick = () => onStart([...$('nm').querySelectorAll('input')].map((x, i) => x.value.trim() || `玩家${i + 1}`));
}
export const closeSetup = () => { $('veil').hidden = true; };
