// Sends WebSocket commands to the hub and prints one JSON array of their results, in order.
// Usage: node ws.mjs '{"type": "config/area_registry/list"}' '{"type": "lovelace/dashboards/list"}'
// A failed command prints {"error": {...}} in its place. Needs Node 22 or newer (built-in WebSocket).
const { HA_HUB_HOST, HA_ADMIN_TOKEN } = process.env;
if (!HA_HUB_HOST || !HA_ADMIN_TOKEN) { console.error('HA_HUB_HOST or HA_ADMIN_TOKEN is not set'); process.exit(2); }
const commands = process.argv.slice(2).map((a) => JSON.parse(a));
if (!commands.length) { console.error('usage: node ws.mjs <command json> [...]'); process.exit(2); }

const results = [];
const ws = new WebSocket(`ws://${HA_HUB_HOST}/api/websocket`);
const timer = setTimeout(() => { console.error('timed out after 60 s'); process.exit(1); }, 60000);
const next = () => {
  if (results.length === commands.length) {
    console.log(JSON.stringify(results, null, 1));
    clearTimeout(timer);
    ws.close();
    return;
  }
  ws.send(JSON.stringify({ ...commands[results.length], id: results.length + 1 }));
};
ws.onerror = () => { console.error(`could not connect to ws://${HA_HUB_HOST}/api/websocket`); process.exit(1); };
ws.onmessage = (ev) => {
  const m = JSON.parse(ev.data);
  if (m.type === 'auth_required') ws.send(JSON.stringify({ type: 'auth', access_token: HA_ADMIN_TOKEN }));
  else if (m.type === 'auth_invalid') { console.error('the hub refused the token'); process.exit(1); }
  else if (m.type === 'auth_ok') next();
  else if (m.type === 'result' && m.id === results.length + 1) {
    results.push(m.success ? m.result : { error: m.error });
    next();
  }
};
