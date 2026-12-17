#!/usr/bin/env python3
"""Собирает index.html для GitHub Pages из rubik_frch.py.
Запуск:  python build.py   ->  появится index.html рядом."""
import json, importlib.util, pathlib
here = pathlib.Path(__file__).parent
spec = importlib.util.spec_from_file_location("rubik_frch", here / "rubik_frch.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

html = m.HTML.replace("__DATA__", json.dumps({'st': m.build(), 'sol': m.SOL}, ensure_ascii=False))

SOLVER = r"""
let _sw=null;
function solveFacelets(f){
  const bad='Такой кубик получить поворотами нельзя. Проверьте цвета: возможно, где-то перепутан цвет угла или ребра.';
  for(const k of 'URFDLB')if(f.split(k).length!=10)return Promise.resolve({error:bad});
  return new Promise(res=>{
    if(!_sw)_sw=new Worker('lib/solver-worker.js');
    const w=_sw;let done=false;
    const fin=r=>{if(done)return;done=true;clearTimeout(t);w.onmessage=null;res(r)};
    const t=setTimeout(()=>{w.terminate();_sw=null;fin({error:bad})},25000);
    w.onmessage=e=>fin(e.data.error?{error:bad}:{moves:e.data.moves});
    w.onerror=()=>{_sw=null;fin({error:'Не удалось запустить решатель.'})};
    w.postMessage({f});
  });
}
"""
old = "const r=await(await fetch('/solve?f='+K.map(k=>net[k].map(v=>m[v]).join('')).join(''))).json();"
new = "const r=await solveFacelets(K.map(k=>net[k].map(v=>m[v]).join('')).join(''));"
assert old in html, "не нашёл вызов /solve"
html = html.replace(old, new)
old2 = "pop('Нет связи с сервером. Запущен ли rubik_fridrich.py?')"
assert old2 in html
html = html.replace(old2, "pop('Ошибка решателя. Обновите страницу и попробуйте ещё раз.')")
assert "$('sv').onclick=async()=>{" in html
html = html.replace("$('sv').onclick=async()=>{", SOLVER + "$('sv').onclick=async()=>{", 1)
(here / "index.html").write_bytes(html.encode("utf-8"))
print("Готово: index.html", len(html)//1024, "КБ")
