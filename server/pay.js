// The payment steps of One Mic and Perigon, changed for Magnar's items. Pi's own answer and the public chain decide; the phone is never trusted.
import { sale } from '../src/gear.js';
const price = p => typeof p?.metadata?.item === 'string' && sale(p.metadata.item)?.pi || 0;
// Checked before the person pays. settled() makes the final decision afterwards.
export function problem(p, want) {
  if (!p || typeof p !== 'object' || !p.status) return 'Pi does not know this payment'; if (p.identifier !== want.id) return 'Wrong payment'; if (p.direction !== 'user_to_app') return 'Wrong kind of payment'; if (p.network !== want.network) return 'Wrong Pi network';
  if (p.metadata?.kind !== 'magnar-item' || !price(p)) return 'This payment is not for Magnar'; if (Number(p.amount) !== price(p)) return 'Wrong amount'; if (p.status.cancelled || p.status.user_cancelled) return 'This payment was cancelled'; return '';
}
// Is it really paid? Pi's server and the public chain must both agree.
export function settled(p, tx, want) {
  if (!p?.status || p.identifier !== want.id) return 'unknown-payment'; if (p.direction !== 'user_to_app') return 'wrong-direction'; if (p.network !== want.network) return 'wrong-network'; if (p.user_uid !== want.uid) return 'someone-elses-payment';
  if (p.metadata?.kind !== 'magnar-item' || p.metadata.item !== want.item) return 'another-item'; if (!(want.pi > 0) || Number(p.amount) !== want.pi) return 'wrong-amount'; if (p.status.cancelled || p.status.user_cancelled) return 'cancelled';
  if (!p.status.developer_completed || !p.status.transaction_verified || !p.transaction?.verified) return 'not-finished'; if (!tx || tx.id !== p.transaction.txid || tx.successful !== true) return 'not-on-chain'; if (tx.memo !== p.identifier) return 'chain-memo-differs';
  if (tx.from !== p.from_address || tx.to !== p.to_address || Number(tx.amount) !== want.pi || tx.asset !== 'native') return 'chain-differs'; return '';
}
const no = why => ({ ok: false, why });
// One Till handles one payment, one step at a time, so a repeat can never count twice.
export class Till {
  constructor(d) { this.d = d; this.line = Promise.resolve(); }
  next(job) { const r = this.line.then(job); this.line = r.catch(() => { }); return r; }
  // seen: what Pi just told our own server about this payment, asked while it was still finding out who is calling.
  approve(id, me, seen) { return this.next(async () => {
    const { store, pi, network } = this.d, p = seen || await pi.get(id), bad = problem(p, { id, network }); if (bad) return no(bad); if (p.user_uid !== me.uid) return no('This payment belongs to someone else');
    const old = await store.get('rec'), item = p.metadata.item; if (!old?.uid) { const wrong = await this.d.mayPay(me.username, item); if (wrong) return no(wrong); }
    // The price is written down now, so a later change of prices can never spoil a payment that is under way.
    await store.put('rec', { ...old, uid: me.uid, username: me.username, item, pi: old?.pi || price(p) }); if (!p.status.developer_approved) { const a = await pi.approve(id); if (!a?.status?.developer_approved) return no('Pi did not accept the approval'); } return { ok: true };
  }); }
  complete(id, txid) { return this.next(async () => {
    const { store, pi, chain, network, paid } = this.d, rec = await store.get('rec'); if (!rec?.uid) return no('This payment was never approved here'); if (rec.result) return rec.result;
    // Pi and the chain are asked at the same moment. Both answers are still needed, and settled() compares them.
    const early = txid ? chain(txid).catch(() => null) : null; let p = await pi.get(id); if (!p?.status || p.identifier !== id) return no('Pi does not know this payment'); if (p.status.cancelled || p.status.user_cancelled) return no('This payment was cancelled');
    if (!p.status.developer_completed) { if (!txid) return no('No transaction yet'); if (p.transaction && p.transaction.txid !== txid) return no('Wrong transaction'); const done = await pi.complete(id, txid); p = done?.status && done.identifier === id ? done : await pi.get(id); }
    const on = p?.transaction?.txid, first = await early, tx = !on ? null : first?.id === on && first.successful === true ? first : await chain(on), said = settled(p, tx, { id, uid: rec.uid, network, item: rec.item, pi: rec.pi }); if (said === 'not-finished' || said === 'not-on-chain') return { ok: false, wait: true, why: 'Not confirmed yet', said };
    if (said) { const result = { ok: false, why: said, said }; await store.put('rec', { ...rec, result }); return result; }
    const given = await paid({ id, username: rec.username, item: rec.item, pi: rec.pi }); if (!given?.ok) return { ok: false, wait: true, why: 'Paid. Handing it over' }; const result = { ok: true, item: rec.item }; await store.put('rec', { ...rec, txid: p.transaction.txid, result }); return result;
  }); }
}
export function piApi(env, base = env.PI_API || 'https://api.minepi.com/v2') {
  const call = async (path, method = 'GET', body, auth = 'Key ' + (env.PI_NETWORK_API_KEY || '').trim()) => {
    const r = await fetch(base + path, { method, signal: AbortSignal.timeout(15000), headers: { authorization: auth, ...(body ? { 'content-type': 'application/json' } : {}) }, body: body && JSON.stringify(body) }); if (!r.ok) { console.log('Pi answered', r.status, 'to', method, path.replace(/payments\/[^/]+/, 'payments/…')); await r.body?.cancel(); return null; } return r.json();
  }, at = id => '/payments/' + encodeURIComponent(id);
  return { get: id => call(at(id)), approve: id => call(at(id) + '/approve', 'POST'), complete: (id, txid) => call(at(id) + '/complete', 'POST', { txid }), me: token => call('/me', 'GET', null, 'Bearer ' + token) };
}
// Reads one transaction from Pi's public chain. Anything but a single plain payment is refused.
export function readChain(t, ops) { if (!t?.id || !Array.isArray(ops)) return null; const o = ops.length === 1 && ops[0].type === 'payment' && ops[0].transaction_hash === t.id ? ops[0] : {}; return { id: t.id, successful: t.successful, memo: t.memo_type === 'text' ? t.memo : '', from: o.from, to: o.to, amount: o.amount, asset: o.asset_type }; }
export const chainApi = base => async txid => { if (!/^[a-f0-9]{64}$/i.test(txid)) return null; const get = async path => { const r = await fetch(base + path, { signal: AbortSignal.timeout(15000) }); if (!r.ok) { await r.body?.cancel(); return null; } return r.json(); }, [t, o] = await Promise.all([get('/transactions/' + txid), get('/transactions/' + txid + '/operations?limit=5')]); return readChain(t, o?._embedded?.records); };
