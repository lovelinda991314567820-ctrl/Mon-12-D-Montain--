// JSON API 封裝:所有請求都帶 gid,動作另帶版本 ver
let gid = null;
const J = { 'Content-Type': 'application/json' };
async function req(url, opt) { const r = await fetch(url, opt); return [r.ok, await r.json().catch(() => ({ error: '伺服器回應異常' }))]; }
export async function newGame(body) { const res = await req('/api/new', { method: 'POST', headers: J, body: JSON.stringify(body) }); if (res[0]) gid = res[1].gid; return res; }
export const action = body => req('/api/action', { method: 'POST', headers: J, body: JSON.stringify({ gid, ...body }) });
