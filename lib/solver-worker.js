// Решатель Кубика (метод Кочемба) в фоне, чтобы страница не зависала
importScripts('cube.js', 'solve.js');
let ready = false;
self.onmessage = (e) => {
  try {
    if (!ready) { Cube.initSolver(); ready = true; }
    const c = Cube.fromString(e.data.f);
    if (c.isSolved()) return self.postMessage({ moves: '' });
    const moves = c.solve();
    if (moves === null || moves === undefined) return self.postMessage({ error: 'bad' });
    const chk = Cube.fromString(e.data.f); chk.move(moves);
    if (!chk.isSolved()) return self.postMessage({ error: 'bad' });
    self.postMessage({ moves: moves.trim() });
  } catch (err) { self.postMessage({ error: 'bad' }); }
};
