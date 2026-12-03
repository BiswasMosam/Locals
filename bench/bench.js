// The bench's record of what happened on a page: what was tapped, typed and sent, kept in the tab's session storage
// so it survives moving between pages. Nothing here is on the screen, so a local never reads it. When a run ends,
// town/web.py saves it into the run folder's observed.json, which is where every bench number is read from.
const Bench = {
  read() {
    try { return JSON.parse(sessionStorage.getItem('bench') || '[]'); } catch (e) { return []; }
  },
  log(kind, data = {}) {
    const list = Bench.read();
    list.push({ kind, at: Date.now(), ...data });
    sessionStorage.setItem('bench', JSON.stringify(list));
  },
  // Which experiment and version this tab is on, set by the first page (a.html or b.html) and read by the rest.
  start(exp, version, extra = {}) {
    sessionStorage.setItem('bench-exp', JSON.stringify({ exp, version, ...extra }));
    Bench.log('page', { exp, version, path: location.pathname + location.search });
  },
  where() {
    try { return JSON.parse(sessionStorage.getItem('bench-exp') || '{}'); } catch (e) { return {}; }
  },
  page() {
    const w = Bench.where();
    Bench.log('page', { exp: w.exp, version: w.version, path: location.pathname + location.search });
    return w;
  },
};
