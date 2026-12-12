// Liaison entre deux joueurs en ligne. Les messages passent par Supabase Realtime (diffusion simple,
// rien n'est écrit en base). Avec ?net=local, un BroadcastChannel du navigateur sert aux tests.
const SUPABASE_URL = 'https://kewhaizyafzxktcsswrj.supabase.co';
const SUPABASE_KEY = 'sb_publishable_JnH9Iv4yGVIl37ZsW6M4yA_d-aP_Jwr';   // clé publique, faite pour être côté navigateur

const ALPHABET = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
export const newCode = () => Array.from({ length: 4 }, () => ALPHABET[Math.floor(Math.random() * ALPHABET.length)]).join('');

function loadScript(src) {
  return new Promise((ok, ko) => {
    if (window.supabase) return ok();
    const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => ko(new Error('Chargement impossible'));
    document.head.appendChild(s);
  });
}

// Renvoie { send(type, data), close(), onMessage, onPeers } une fois connecté au salon.
export async function joinRoom(code) {
  const id = Math.random().toString(36).slice(2, 10);
  const room = { id, onMessage: () => {}, onPeers: () => {}, peers: 1 };
  if (new URLSearchParams(location.search).get('net') === 'local') {
    const bc = new BroadcastChannel('tirparty-' + code), seen = {};
    const tick = () => { bc.postMessage({ type: '_here', from: id }); const now = Date.now(); const n = 1 + Object.values(seen).filter(t => now - t < 2500).length; if (n !== room.peers) { room.peers = n; room.onPeers(n); } };
    bc.onmessage = e => { const m = e.data; if (m.type === '_here') { seen[m.from] = Date.now(); tick(); } else if (m.type === '_bye') { seen[m.from] = 0; tick(); } else room.onMessage(m.type, m.data); };
    const timer = setInterval(tick, 800); tick();
    room.send = (type, data) => bc.postMessage({ type, data, from: id });
    room.close = () => { clearInterval(timer); bc.postMessage({ type: '_bye', from: id }); bc.close(); };
    return room;
  }
  await loadScript('vendor/supabase.js');
  const client = window.supabase.createClient(SUPABASE_URL, SUPABASE_KEY, { auth: { persistSession: false } });
  const ch = client.channel('tirparty-' + code, { config: { broadcast: { self: false }, presence: { key: id } } });
  ch.on('broadcast', { event: 'm' }, ({ payload }) => room.onMessage(payload.type, payload.data));
  ch.on('presence', { event: 'sync' }, () => { const n = Object.keys(ch.presenceState()).length; if (n !== room.peers) { room.peers = n; room.onPeers(n); } });
  room.send = (type, data) => { ch.send({ type: 'broadcast', event: 'm', payload: { type, data } }); };
  room.close = () => { try { ch.unsubscribe(); client.removeAllChannels(); } catch (e) { /* déjà fermé */ } };
  await new Promise((ok, ko) => {
    const to = setTimeout(() => ko(new Error('Connexion trop longue')), 12000);
    ch.subscribe(status => {
      if (status === 'SUBSCRIBED') { clearTimeout(to); ch.track({ at: Date.now() }); ok(); }
      else if (status === 'CHANNEL_ERROR' || status === 'TIMED_OUT') { clearTimeout(to); ko(new Error('Connexion impossible')); }
    });
  });
  return room;
}
