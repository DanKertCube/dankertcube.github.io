#!/usr/bin/env python3
"""3D кубик Рубика: свободный режим, обучение (Фридрих / послойный), тренировка этапов, решение, таймер.
Запуск: python rubik_fridrich.py  -> http://localhost:8000
Проверка алгоритмов: --check; для режима «Решить»: pip install kociemba
Базовое положение: белый снизу, жёлтый сверху, зелёный спереди."""
import http.server, threading, webbrowser, json, sys

I3 = [[1,0,0],[0,1,0],[0,0,1]]
def mm(A,B): return [[sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mvv(A,v): return [sum(A[i][k]*v[k] for k in range(3)) for i in range(3)]
def tp(A): return [list(r) for r in zip(*A)]
R90 = {'R':[[1,0,0],[0,0,-1],[0,1,0]], 'U':[[0,0,-1],[0,1,0],[1,0,0]], 'F':[[0,-1,0],[1,0,0],[0,0,1]]}
R90['L']=tp(R90['R']); R90['D']=tp(R90['U']); R90['B']=tp(R90['F'])
AX = {'R':0,'L':0,'U':1,'D':1,'F':2,'B':2}
MV = {'R':('R',[1]),'r':('R',[0,1]),'M':('L',[0]),'L':('L',[-1]),'l':('L',[-1,0]),'U':('U',[-1]),'u':('U',[-1,0]),
      'E':('D',[0]),'D':('D',[1]),'d':('D',[0,1]),'F':('F',[1]),'f':('F',[0,1]),'S':('F',[0]),'B':('B',[-1]),
      'b':('B',[-1,0]),'x':('R',[-1,0,1]),'y':('U',[-1,0,1]),'z':('F',[-1,0,1])}

def inv1(m): return m[0] if m[1:]=="'" else m if m[1:]=='2' else m+"'"
def inv(a): return ' '.join(inv1(m) for m in reversed(a.split()))
def mir(a):
    mp = dict(R='F',F='R',U='U',L='B',B='L',D='D')
    return ' '.join(mp[m[0]]+{"":"'","'":"","2":"2"}[m[1:]] for m in a.split())

def sim(alg):
    cs = {(x,y,z):[[x,y,z],I3] for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1)}
    for m in alg.split():
        f,Ls = MV[m[0]]; a = AX[f]; Rm = R90[f]
        if m[1:]=="'": Rm = tp(Rm)
        if m[1:]=='2': Rm = mm(Rm,Rm)
        for c in cs.values():
            if c[0][a] in Ls: c[0]=mvv(Rm,c[0]); c[1]=mm(Rm,c[1])
    pf,pu = cs[(0,0,1)][0], cs[(0,-1,0)][0]; c1=[-v for v in pu]
    c0=[c1[1]*pf[2]-c1[2]*pf[1],c1[2]*pf[0]-c1[0]*pf[2],c1[0]*pf[1]-c1[1]*pf[0]]
    Qi = [c0,c1,pf]
    for c in cs.values(): c[0]=mvv(Qi,c[0]); c[1]=mm(Qi,c[1])
    return cs

def ok_base(cs, free=()):
    return all(c[0]==list(k) for k,c in cs.items() if k.count(0)==2) and all(c[0]==list(k) and c[1]==I3 for k,c in cs.items() if k[1]>=0 and k not in free and k.count(0)<2)

def ok(kind, a):
    try: cs = sim(a)
    except Exception: return False
    if kind=='c1': return ok_base(cs, tuple(k for k in cs if (k[1]==1 and k.count(0)==0) or (k[1]==0 and k.count(0)==1)))
    if kind=='c2': return ok_base(cs, tuple(k for k in cs if k[1]==0 and k.count(0)==1))
    if kind=='f2l': return ok_base(cs, ((1,0,1),(1,1,1)))
    if kind=='oll': return ok_base(cs)
    if kind=='pll': return ok_base(cs) and all(c[1][1][1]==1 for k,c in cs.items() if k[1]==-1)
    return ok_base(cs, tuple(k for k in cs if k[1]==1 and k.count(0)==1))

def f2l_class(a):
    cs = sim(inv(a)); st = [(tuple(cs[k][0]), [list(x) for x in cs[k][1]]) for k in [(1,1,1),(1,0,1)]]
    UM = [[0,0,-1],[0,1,0],[1,0,0]]; best = None
    for k in range(4):
        t = []
        for p,M in st:
            if p[1]==-1:
                for _ in range(k): p = (-p[2],p[1],p[0]); M = mm(UM,M)
            t.append((p,tuple(map(tuple,M))))
        key = tuple(t); best = key if best is None or key<best else best
    return best
def sig(a): return tuple((k,tuple(c[0]),tuple(map(tuple,c[1]))) for k,c in sorted(sim(inv(a)).items()))

OLL = """R U2 R2 F R F' U2 R' F R F'|F R U R' U' F' f R U R' U' f'|f R U R' U' f' U' F R U R' U' F'|f R U R' U' f' U F R U R' U' F'|r' U2 R U R' U r|r U2 R' U' R U' r'|r U R' U R U2 r'|r' U' R U' R' U2 r|R U R' U' R' F R2 U R' U' F'|R U R' U R' F R F' R U2 R'|r U R' U R' F R F' R U2 r'|F R U R' U' F' U F R U R' U' F'|F U R U2 R' U' R U R' F'|R' F R U R' F' R F U' F'|r' U' r R' U' R U r' U r|r U r' R U R' U' r U' r'|R U R' U R' F R F' U2 R' F R F'|r U R' U R U2 r2 U' R U' R' U2 r|r' R U R U R' U' r R2 F R F'|M U R U R' U' M2 U R U' r'|R U2 R' U' R U R' U' R U' R'|R U2 R2 U' R2 U' R2 U2 R|R2 D R' U2 R D' R' U2 R'|r U R' U' r' F R F'|F' r U R' U' r' F R|R U2 R' U' R U' R'|R U R' U R U2 R'|r U R' U' r' R U R U' R'|R U R' U' R U' R' F' U' F R U R'|F R' F R2 U' R' U' R U R' F2|R' U' F U R U' R' F' R|L U F' U' L' U L F L'|R U R' U' R' F R F'|R U R2 U' R' F R U R U' F'|R U2 R2 F R F' R U2 R'|R' U' R U' R' U R U R B' R' B|F R' F' R U R U' R'|R U R' U R U' R' U' R' F R F'|L F' L' U' L U F U' L'|R' F R U R' U' F' U R|R U R' U R U2 R' F R U R' U' F'|R' U' R U' R' U2 R F R U R' U' F'|f' L' U' L U f|f R U R' U' f'|F R U R' U' F'|R' U' R' F R F' U R|F' L' U' L U L' U' L U F|F R U R' U' R U R' U' F'|r U' r2 U r2 U r2 U' r|r' U r2 U' r2 U' r2 U r'|F U R U' R' U R U' R' F'|R U R' U R U' B U' B' R'|r' U' R U' R' U R U' R' U2 r|r U R' U R U' R' U R U2 r'|R U2 R2 U' R U' R' U2 F R F'|F R U R' U' R F' r U R' U' r'|R U R' U' M' U R U' r'""".split('|')
PLL = [("Aa","x R' U R' D2 R U' R' D2 R2"),("Ab","x R2 D2 R U R' D2 R U' R"),("E","x' R U' R' D R U R' D' R U R' D R U' R' D'"),
("F","R' U' F' R U R' U' R' F R2 U' R' U' R U R' U R"),("Ga","R2 U R' U R' U' R U' R2 U' D R' U R D'"),("Gb","R' U' R U D' R2 U R' U R U' R U' R2 D"),
("Gc","R2 U' R U' R U R' U R2 U D' R U' R' D"),("Gd","R U R' U' D R2 U' R U' R' U R' U R2 D'"),("H","M2 U M2 U2 M2 U M2"),
("Ja","R' U L' U2 R U' R' U2 R L"),("Jb","R U R' F' R U R' U' R' F R2 U' R'"),("Na","R U R' U R U R' F' R U R' U' R' F R2 U' R' U2 R U' R'"),
("Nb","R' U R U' R' F' U' F R U R' F R' F' R U' R"),("Ra","R U' R' U' R U R D R' U' R D' R' U2 R'"),("Rb","R2 F R U R U' R' F' R U2 R' U2 R"),
("T","R U R' U' R' F R2 U' R' U' R U R' F'"),("Ua","R U' R U R U R U' R' U' R2"),("Ub","R2 U R U R' U' R' U' R' U R'"),
("V","R' U R' U' y R' F' R2 U' R' U R' F R F"),("Y","F R U' R' U' R U R' F' R U R' U' R' F R F'"),("Z","M' U M2 U M2 U M' U2 M2")]
PG = {**dict.fromkeys(["H","Ua","Ub","Z"],"Только рёбра"),**dict.fromkeys(["Aa","Ab","E"],"Только углы")}
F2L41 = ["F' U F",
"F' U' F",
"R U R'",
"R U' R'",
"F' U2 F R U R'",
"F U2 F2 U' F2 U' F'",
"F' U F U F' U' F",
"F' U F U' F' U F",
"F' U F U' F' U' F",
"F' U F U2 F' U' F",
"F' U F U2 R U R'",
"F' U' F U F' U' F",
"F' U' F U R U' R'",
"F' U2 F U F' U' F",
"F2 U2 R' F R U2 F2",
"R U R' F R' F' R",
"R U R' U R U' R'",
"R U R' U' R U R'",
"R U R' U2 R U' R'",
"R U' R' U R U R'",
"R U' R' U R U' R'",
"R U' R' U' R U R'",
"R U' R' U2 F' U' F",
"R U2 R' U' R U R'",
"R U2 R' U2 R U' R'",
"R' U2 R2 U R2 U R",
"R2 U2 F R2 F' U2 R2",
"U F R' F' R F' U' F",
"U F' U' F U2 F' U' F",
"U R U2 R' U R U' R'",
"U' F' U2 F U' F' U F",
"U' R U R' U2 R U R'",
"U' R' F R F' R U R'",
"F2 U2 R' F2 R U2 F U' F",
"R F U R U' R' F' U' R'",
"R U F R U R' U' F' R'",
"F' U F U' F' U2 F U' F' U F",
"F' U' F U F' U' F U F' U' F",
"F' U' F U2 F' U' F U F' U' F",
"R U R' U2 R U R' U' R U R'",
"R U' R' U R U2 R' U R U' R'"]
CROSS = ["F2","F","F'"]

F2LG = {(True,True):"Угол и ребро сверху",(True,False):"Угол сверху, ребро в слоте",(False,True):"Угол в слоте, ребро сверху",(False,False):"Оба в слоте"}
def group(kind, a):
    cs = sim(inv(a))
    if kind=='oll':
        o = [c[0] for k,c in cs.items() if k[1]==-1 and (k[0]==0)!=(k[2]==0) and c[1][1][1]==1]
        return {4:"Крест",0:"Точка"}.get(len(o)) or ("Г-форма" if sum(x*y for x,y in zip(*o))==0 else "Линия")
    c,e = cs[(1,1,1)][0][1], cs[(1,0,1)][0][1]
    return F2LG[(c==-1, e==-1)]

SOL={}; DROPPED=[]
def build():
    global SOL
    global DROPPED
    DROPPED=[]
    GO=list(F2LG.values())
    f=sorted([a for a in F2L41 if ok('f2l',a)],key=lambda a:(GO.index(group('f2l',a)),len(a.split()),a))
    o=[(i+1,a) for i,a in enumerate(OLL) if ok('oll',a)]
    p=[(n,a) for n,a in PLL if ok('pll',a)]
    import re
    ex=[a for a in ["R' F R' B2 R F' R' B2 R2","R B' R' F R B R' F' R B R' F R B' R' F'"] if ok('pll',a)]
    SOL={"f2l":f,"oll":[a for _,a in o],"pll":[a for _,a in p if not re.search('[xyz]',a)]+ex}
    pd=dict(PLL)
    G1,G2="Шаг 1: жёлтый крест","Шаг 2: жёлтые углы"
    o2=[("Точка","F R U R' U' F' f R U R' U' f'",G1),("Г-форма","F U R U' R' F'",G1),("Линия","F R U R' U' F'",G1),
        ("Sune","R U R' U R U2 R'",G2),("Anti-Sune","R U2 R' U' R U' R'",G2),("H","R U2 R' U' R U R' U' R U' R'",G2),
        ("Pi","R U2 R2 U' R2 U' R2 U2 R",G2),("U (фары)","R2 D R' U2 R D' R' U2 R'",G2),("T","r U R' U' r' F R F'",G2),("L","F' r U R' U' r' F R",G2)]
    H1,H2="Шаг 1: углы","Шаг 2: рёбра"
    p2=[("A-перестановка (фары есть)","R' F R' B2 R F' R' B2 R2",H1),("Y-перестановка (фар нет)",pd["Y"],H1),
        ("Ua",pd["Ua"],H2),("Ub",pd["Ub"],H2),("H (рёбра напротив)",pd["H"],H2),("Z (рёбра рядом)",pd["Z"],H2)]
    mk=lambda n,k,t,it,kd:{"m":0,"n":n,"k":k,"t":t,"cases":[{"n":cn,"a":a,"g":g} for cn,a,g in it if ok(kd,a)]}
    R4="R U R' U'"
    spec=[("2 Белые углы","corn","c1","Как начать: белый угол над своим местом.",[("Угол ×1",R4),("Угол ×3"," ".join([R4]*3)),("Угол ×5"," ".join([R4]*5))]),
     ("3 Второй слой","mid","c2","Как начать: ребро без жёлтого против своего центра.",[("Ребро вправо","U R U' R' U' F' U F"),("Ребро влево","U' L' U L U F U' F'")]),
     ("4 Жёлтый крест","ycross","oll","Как начать: смотрим на жёлтые рёбра сверху.",[("Линия","F R U R' U' F'"),("Г-форма","F U R U' R' F'"),("Точка","F R U R' U' F' U2 F U R U' R' F'")]),
     ("5 Жёлтые углы","ycorn","oll","Как начать: жёлтый крест уже есть.",[("Sune","R U R' U R U2 R'"),("Anti-Sune","R U2 R' U' R U' R'")]),
     ("6 Углы по местам","ycp","pll","Как начать: ищем «фары» (два одинаковых угла рядом).",[("Три угла","R' F R' B2 R F' R' B2 R2"),("Обмен двух углов","R U R' U' R' F R2 U' R' U' R U R' F'")]),
     ("7 Рёбра по местам","yep","pll","Как начать: смотрим, какие рёбра совпали с центрами.",[(n,a) for n,a in p if n in("Ua","Ub","H","Z")])]
    DROPPED.extend((n,a) for n,k,kd,t,cs in spec for cn,a in cs if not ok(kd,a))
    lbl=[{"n":"1 Крест","k":"cross","t":"","m":1,"cases":[]}]+[{"n":n,"k":k,"t":t,"m":1,"cases":[{"n":cn,"a":a,"g":"Алгоритмы"} for cn,a in cs if ok(kd,a)]} for n,k,kd,t,cs in spec]
    return lbl+[
     {"n":"1 Крест","k":"cross","t":"","m":0,"cases":[]},
     {"m":0,"n":"2 F2L","k":"f2l","t":"Как начать: найди угол и ребро одного слота.",
      "cases":[{"n":"F2L %d"%(i+1),"a":a,"g":group('f2l',a)} for i,a in enumerate(f)]},
     mk("3 OLL 2-look","oll2","Как начать: два шага. Сначала жёлтый крест, потом жёлтые углы.",o2,'oll'),
     mk("4 PLL 2-look","pll2","Как начать: два шага. Сначала углы (если после A-перестановки углы не встали, повтори её; без «фар» сделай Y, потом A), затем рёбра.",p2,'pll'),
     {"m":0,"n":"5 OLL (полный)","k":"oll","t":"Как начать: жёлтый вверх, найди такой же рисунок.",
      "cases":[{"n":"OLL %d"%n,"a":a,"g":group('oll',a)} for n,a in o]},
     {"m":0,"n":"6 PLL (полный)","k":"pll","t":"Как начать: найди «фары» (два одинаковых угла рядом).",
      "cases":[{"n":n,"a":a,"g":PG.get(n,"Углы и рёбра")} for n,a in p]}
    ]

def check():
    st = build()
    bad=[("OLL",i+1) for i,a in enumerate(OLL) if not ok('oll',a)]+[("PLL",n) for n,a in PLL if not ok('pll',a)]
    bad+=[("F2L",a) for a in F2L41 if not ok('f2l',a)]
    print("не прошли:", bad, "| молча выброшено из этапов:", DROPPED)
    f2l=[c["a"] for x in st if x["k"]=="f2l" for c in x["cases"]]
    cl={f2l_class(a) for a in f2l}
    print("F2L: случаев", len(f2l), "| различных", len(cl), "(нужно 41)")
    print({x["n"]+("*" if x["m"] else ""): len(x["cases"]) for x in st})

HTML = r"""<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Кубик Рубика: Фридрих</title><style>
body{margin:auto;max-width:560px;padding:14px;background:#141416;color:#eaeaea;font:15px/1.45 system-ui,sans-serif}
h1{font-size:20px;margin:4px 0 10px;display:flex;justify-content:space-between;align-items:center}
button{background:#1b1b1e;color:#eaeaea;border:1px solid #333;border-radius:14px;padding:11px 12px;font-size:15px;cursor:pointer}
button.on{background:#0a2540;border-color:#2a6fb5;color:#6fb0ff}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0}.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:8px 0}.g3 button{padding:11px 2px;font-size:13px}
.row{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}.row button{padding:7px 11px;border-radius:12px}.sc{max-height:128px;overflow:auto}
#sc{height:230px;perspective:650px;display:flex;align-items:center;justify-content:center;touch-action:none;cursor:grab;overflow:hidden}
#cube{position:relative;width:0;height:0;transform-style:preserve-3d}
.cb{position:absolute;width:44px;height:44px;left:-22px;top:-22px;transform-style:preserve-3d}
.f{position:absolute;width:44px;height:44px;border:3px solid #111;box-sizing:border-box;border-radius:5px}
.ch{padding:6px 10px;border:1px solid #333;border-radius:10px;font:14px monospace;cursor:pointer}.ch.d{opacity:.4}.ch.n{border-color:#6fb0ff;color:#6fb0ff}
.mu{color:#9a9aa0;font-size:14px}#stat{text-align:center;color:#bbb;margin:6px 0;white-space:pre-line}#pt{white-space:pre-line}
#inf{width:32px;height:32px;padding:0;border-radius:50%;font-size:16px}#ip{background:#1b1b1e;border:1px solid #333;border-radius:14px;padding:10px 14px;margin-bottom:8px;line-height:1.7}
#pal button{width:40px;height:40px;padding:0;border-radius:50%}#pal button.on{outline:3px solid #6fb0ff}</style></head><body>
<h1>Кубик Рубика <button id="inf">i</button></h1>
<div id="ip" hidden>R — право<br>L — лево<br>U — верх<br>D — низ<br>F — перед<br>B — зад<br>Без штриха — по часовой (смотрим на грань)<br>R' — против часовой<br>R2 — два раза<br>r, f, u — две грани сразу<br>M, E, S — средние слои<br>Белый низ, жёлтый верх, зелёный перед</div>
<div class="g3" id="md"></div>
<div id="L1"><div class="g2" id="mt"></div><div class="g2" id="st"></div><div class="row" id="gr"></div><div class="row sc" id="cl"></div><div class="mu" id="tx"></div></div>
<div id="trbox" style="display:none;margin:8px 0">
<div class="mu" style="margin-bottom:6px">Тренировка этапа: предыдущие шаги уже собраны, нужно сделать только текущий.</div>
<div class="row" id="trlv"></div>
<div class="g2"><button id="trgen">Новая позиция</button><button id="trhint">Подсказка</button></div>
<div class="mu" id="trinfo"></div>
</div>
<div id="sc"><div id="cube"></div></div>
<div id="S"><div id="inp"><div class="row" id="sm" style="justify-content:center"></div>
<div class="mu" style="text-align:center;margin:4px 0">Выберите цвет и нажимайте на наклейки куба</div>
<div class="row" id="pal" style="justify-content:center"></div><div style="display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:center"><button id="pv">‹ Назад</button><span id="sn" class="mu"></span><button id="nx">Далее ›</button></div></div><div class="g2"><button id="sv">Решить</button><button id="cc">Очистить</button></div></div>
<div id="L2"><div id="stat"></div><div class="row" id="ch" style="justify-content:center"></div>
<div class="g2"><button id="bk">‹ Назад</button><button id="fw">Вперёд ›</button><button id="rs">⏮ Сначала</button><button id="au">▷ Автопоказ</button></div>
<div class="g2" id="lx"><button id="sl">Перемешать</button><button id="hd">Скрыть ненужное</button></div></div>
<div id="free"><div class="row" id="mb"></div><div class="g2"><button id="sf">Перемешать</button><button id="un">Отменить ход</button></div><button id="rf" style="width:100%">Сбросить</button></div>
<div id="T" style="display:none;text-align:center;margin:10px 0"><div class="mu">Для настоящего кубика. Нажми «Старт»: 15 секунд на осмотр, потом сам пойдёт секундомер. Нажми «Стоп», когда соберёшь.</div><div id="tmd" style="font:700 64px monospace;margin:16px 0">0.00</div><button id="tmb" style="width:100%;padding:22px;font-size:20px">Старт</button><div class="g2"><button id="tmx">Сброс</button><button id="tmc">Очистить список</button></div><div class="mu" id="tmh" style="margin-top:8px"></div></div>
<div class="g2" id="vw"><button id="vt">↑ Вид сверху</button><button id="vn">Обычный вид</button></div>
<div id="pp" style="display:none;position:fixed;inset:0;background:#000a;align-items:center;justify-content:center;padding:20px;z-index:9"><div style="background:#1b1b1e;border:1px solid #333;border-radius:16px;padding:18px;max-width:340px"><div id="pt"></div><button id="po" style="width:100%;margin-top:12px">OK</button></div></div>
<script>
const DD=__DATA__,D=DD.st,SOL=DD.sol,$=i=>document.getElementById(i),S=46,CM={Y:'#fd0',W:'#fff',G:'#2a2',B:'#26c',O:'#f80',R:'#d22'},C={U:'Y',D:'W',F:'G',B:'B',R:'O',L:'R'},N={R:[1,0,0],L:[-1,0,0],U:[0,-1,0],D:[0,1,0],F:[0,0,1],B:[0,0,-1]},
T={F:'',B:'rotateY(180deg)',R:'rotateY(90deg)',L:'rotateY(-90deg)',U:'rotateX(90deg)',D:'rotateX(-90deg)'},I=[[1,0,0],[0,1,0],[0,0,1]],cube=$('cube'),sc=$('sc'),
MV={R:['R',[1]],r:['R',[0,1]],M:['L',[0]],L:['L',[-1]],l:['L',[-1,0]],U:['U',[-1]],u:['U',[-1,0]],E:['D',[0]],D:['D',[1]],d:['D',[0,1]],F:['F',[1]],f:['F',[0,1]],S:['F',[0]],B:['B',[-1]],b:['B',[-1,0]],x:['R',[-1,0,1]],y:['U',[-1,0,1]],z:['F',[-1,0,1]]},
NM={R:'правая грань',L:'левая грань',U:'верхняя грань',D:'нижняя грань',F:'передняя грань',B:'задняя грань',r:'две правые грани сразу',l:'две левые грани сразу',u:'два верхних слоя сразу',d:'два нижних слоя сразу',f:'два передних слоя сразу',b:'два задних слоя сразу',M:'средний слой (как L)',E:'средний слой (как D)',S:'средний слой (как F)',x:'весь кубик (как R)',y:'весь кубик (как U)',z:'весь кубик (как F)'};
let stg=D[0],mt=0,ms=[],ls=[],cs=[],chain=Promise.resolve(),rx=-25,ry=-35,dr=null,ml=[],ix=0,tm=0,cur=null,hist=[],lm=0,si=0,hide=false,base=()=>build(),tbl=null,pc='Y';
const net={};for(const k in C){net[k]=Array(9).fill(null);net[k][4]=C[k]}
const tr=A=>A[0].map((_,j)=>A.map(r=>r[j])),mul=(A,B)=>A.map(r=>B[0].map((_,j)=>r[0]*B[0][j]+r[1]*B[1][j]+r[2]*B[2][j])),mv=(A,v)=>A.map(r=>r[0]*v[0]+r[1]*v[1]+r[2]*v[2]),
R90={R:[[1,0,0],[0,0,-1],[0,1,0]],U:[[0,0,-1],[0,1,0],[1,0,0]],F:[[0,-1,0],[1,0,0],[0,0,1]]};R90.L=tr(R90.R);R90.D=tr(R90.U);R90.B=tr(R90.F);
const ax=f=>N[f].findIndex(v=>v),inv1=m=>m[1]=="'"?m[0]:m[1]=='2'?m:m+"'",inv=a=>a.split(' ').reverse().map(inv1),
dsc=m=>m[0]+': '+NM[m[0]]+', '+(m[1]=="'"?'против часовой':m[1]=='2'?'на пол-оборота (2 раза)':'по часовой');
function rt(f,t){const a=ax(f);return R90[f].map((r,i)=>r.map((v,j)=>{const P=(i==j&&i==a)?1:0;return P+Math.cos(t)*((i==j?1:0)-P)+Math.sin(t)*(v-P)}))}
const FM=[],MR={};for(const f of'RUFLDB')for(const s of['',"'",'2'])FM.push(f+s);
FM.forEach(m=>{const t=(m[1]=="'"?-1:1)*(m[1]=='2'?2:1)*Math.PI/2;MR[m]=[ax(m[0]),MV[m[0]][1],rt(m[0],t).map(r=>r.map(Math.round))]});
const ap=(s,m)=>{const[a,Ls,R]=MR[m];return s.map(c=>Ls.includes(c.p[a])?{p:mv(R,c.p),M:mul(R,c.M)}:c)},key=s=>s.map(c=>c.p.join()+c.M.flat().join()).join('|');
function crossSolve(s0){const ws=s0.filter(c=>c.i[1]==1&&(c.i[0]==0)!=(c.i[2]==0)).sort((a,b)=>a.i+''<b.i+''?-1:1);
if(!tbl){tbl=new Map();let q=[[ws.map(c=>({p:c.i,M:I})),[]]];tbl.set(key(q[0][0]),[]);for(let d=0;d<4;d++){const nx=[];for(const[s,p]of q)for(const m of FM)if(!p.length||m[0]!=p[p.length-1][0]){const t=ap(s,m),k=key(t);if(!tbl.has(k)){tbl.set(k,[...p,m]);nx.push([t,[...p,m]])}}q=nx}}
let q=[[ws.map(c=>({p:c.p,M:c.M})),[]]];for(let d=0;d<=4;d++){const nx=[];for(const[s,p]of q){const h=tbl.get(key(s));if(h)return[...p,...(h.length?inv(h.join(' ')):[])];if(d<4)for(const m of FM)if(!p.length||m[0]!=p[p.length-1][0])nx.push([ap(s,m),[...p,m]])}q=nx}return[]}
function put(c,R){const M=R?mul(R,c.M):c.M,p=mv(R||I,c.p).map(v=>v*S);c.e.style.transform=`matrix3d(${M[0][0]},${M[1][0]},${M[2][0]},0,${M[0][1]},${M[1][1]},${M[2][1]},0,${M[0][2]},${M[1][2]},${M[2][2]},0,${p[0]},${p[1]},${p[2]},1)`}
function build(col){cube.innerHTML='';cs=[];for(let x=-1;x<2;x++)for(let y=-1;y<2;y++)for(let z=-1;z<2;z++){const e=document.createElement('div'),fs=[];e.className='cb';
for(const k in T){const n=N[k],o=(n[0]&&n[0]==x)||(n[1]&&n[1]==y)||(n[2]&&n[2]==z),f=document.createElement('div');f.className='f';f.dataset.c=o?(CM[col?col(k,x,y,z):C[k]]||'#555'):'#111';f.dataset.k=k;f.dataset.o=o?1:'';f.style.background=f.dataset.c;f.style.transform=T[k]+' translateZ(22px)';e.appendChild(f);fs.push(f)}
cube.appendChild(e);const c={e,i:[x,y,z],p:[x,y,z],M:I,f:fs};fs.forEach(q=>q._c=c);cs.push(c);put(c)}hd()}
const hl=c=>{const z=c.i.filter(v=>!v).length,k=stg.k;return z==2||(k=='cross'?c.i[1]==1&&z==1:k=='f2l'?c.i+''=='1,1,1'||c.i+''=='1,0,1':k=='corn'?c.i[1]==1:k=='mid'?c.i[1]==0:c.i[1]==-1)};
function hd(){cs.forEach(c=>{const g=hide&&lm==1&&!hl(c);c.f.forEach(f=>{if(f.dataset.o)f.style.background=g?'#3a3a3e':f.dataset.c})})}
const ni=(k,x,y,z)=>{const m={U:[z+1,x+1],D:[1-z,x+1],F:[y+1,x+1],B:[y+1,1-x],R:[y+1,1-z],L:[y+1,z+1]}[k];return m[0]*3+m[1]},nx9=(k,x,y,z)=>net[k][ni(k,x,y,z)],nb=()=>build(nx9);
function go(m,fast){return new Promise(r=>{const[f,Ls]=MV[m[0]],q=m[1],t=(q=="'"?-1:1)*(q=='2'?2:1)*Math.PI/2,a=ax(f),L=cs.filter(c=>Ls.includes(c.p[a]));
const fin=()=>{const R=rt(f,t);L.forEach(c=>{c.p=mv(R,c.p).map(Math.round);c.M=mul(R,c.M).map(w=>w.map(Math.round));put(c)});r()};
if(fast)return fin();const t0=performance.now();(function st(){const u=Math.min(1,(performance.now()-t0)/(q=='2'?450:280));L.forEach(c=>put(c,rt(f,t*u)));u<1?requestAnimationFrame(st):fin()})()})}
const run=a=>{a.split(' ').filter(x=>x).forEach(m=>chain=chain.then(()=>go(m)))};
const rnd=n=>{const s=[];let l='';for(let i=0;i<n;i++){let f;do f='RUFLDB'[Math.random()*6|0];while(f==l);l=f;s.push(f+["","'","2"][Math.random()*3|0])}return s},scr=()=>{const s=rnd(20);chain=chain.then(()=>s.forEach(m=>go(m,true)))};
function btn(t,f,p){const b=document.createElement('button');b.textContent=t;b.onclick=f;p.append(b);return b}
function on(p,b){[...p.children].forEach(x=>x.classList.remove('on'));b.classList.add('on')}
function stop(){clearInterval(tm);tm=0;$('au').textContent='▷ Автопоказ'}
function setMode(m){stop();lm=m;cur=null;ml=[];ms=[];ls=[];ix=0;
$('free').style.display=m?'none':'';
$('L1').style.display=(m==1)?'':'none';
$('S').style.display=m==3?'':'none';
$('L2').style.display=(m&&m<4)?'':'none';
$('T').style.display=m==4?'':'none';$('sc').style.display=m==4?'none':'';$('vw').style.display=m==4?'none':'';
$('lx').style.display=(m==1)?'':'none';
const tb=$('trbox');if(tb)tb.style.display=m==2?'':'none';
on($('md'),$('md').children[m]);
if(m==0){base=()=>build();chain=chain.then(base)}
else if(m==1){selStage(si)}
else if(m==2){initTrain()}
else if(m==4){}
else{inUI(true);sd=0;base=nb;chain=chain.then(base);draw();pal();side(0)}}
const SL=()=>D.filter(s=>s.m==mt);
function mkSt(){$('st').innerHTML='';SL().forEach((s,i)=>btn(s.n,()=>selStage(i),$('st')))}
function setMt(m){mt=m;si=0;on($('mt'),$('mt').children[m]);mkSt();selStage(0)}
function selStage(i){si=i;const s=stg=SL()[i];on($('st'),$('st').children[i]);$('tx').textContent=s.t;$('stat').style.display=s.k=='cross'?'none':'';$('gr').innerHTML='';$('cl').innerHTML='';
if(s.k=='cross')return newCross();const gs=[...new Set(s.cases.map(c=>c.g))];gs.forEach(g=>{const b=btn(g,()=>selGroup(i,g),$('gr'));b.dataset.g=g});selGroup(i,gs[0])}
function selGroup(i,g){const cc=stg.cases;[...$('gr').children].forEach(b=>b.classList.toggle('on',b.dataset.g==g));$('cl').innerHTML='';
cc.filter(c=>c.g==g).forEach(c=>{const b=btn(c.n,()=>{on($('cl'),b);selCase(c)},$('cl'))});$('cl').children[0].click()}
function selCase(c){stop();cur=c;ml=c.a.split(' ');ix=0;
// Чистый кейс: inv(alg). Куб выглядит «почти собранным» —
// поэтому по умолчанию включаем «Скрыть ненужное», чтобы фокус был на нужных кусочках.
// Для реалистичной практики используйте режим «Тренировка».
base=()=>{build();inv(c.a).forEach(m=>go(m,true))};
chain=chain.then(base);if(!hide){$('hd').click()};draw()}
function newCross(){stop();const s=rnd(30);base=()=>{build();s.forEach(m=>go(m,true))};chain=chain.then(base).then(()=>{ml=crossSolve(cs);ix=0;draw()})}
const WHY={'Крест':'Этап: белый крест. Собираем 4 белых ребра внизу, каждое по цвету своего центра.','Белые углы':'Этап: белые углы. Ставим угол над своим местом и вводим его на место правой формулой.','Второй слой':'Этап: второй слой. Ребро без жёлтого ставим против своего центра и уводим в слой формулой вправо или влево.','Жёлтый крест':'Этап: жёлтый крест. Одной формулой делаем крест из жёлтых рёбер сверху.','Жёлтые углы':'Этап: жёлтые углы. Формулой (Sune и подобные) переворачиваем углы, чтобы верх стал жёлтым.','Углы по местам':'Этап: углы по местам. Переставляем жёлтые углы в свои позиции, ищем «фары».','Рёбра по местам':'Этап: рёбра по местам. Переставляем последние 3-4 ребра, остальное не трогаем.','F2L':'Этап: F2L. Угол и ребро собираем парой и вставляем в слот вместе: два нижних слоя сразу.','OLL':'Этап: OLL. Ориентируем последний слой: весь верх становится жёлтым, порядок цветов не важен.','PLL':'Этап: PLL. Переставляем элементы последнего слоя, не портя ориентацию.'};
function draw(){const p=$('ch');p.innerHTML='';ml.forEach((m,i)=>{const s=document.createElement('span');s.className='ch'+(i<ix?' d':i==ix?' n':'');s.textContent=m;s.onclick=()=>jump(i);if(i&&ls[i]&&ls[i]!=ls[i-1])s.style.marginLeft='12px';p.append(s)});
const li=Math.min(ix,ml.length-1),lab=ls[li]||'',ex=ms.length?(WHY[ms[li]]||''):'',sg=ms.length?'['+ms[Math.min(ix,ms.length-1)]+'] ':'';$('stat').textContent=!ml.length?'':ix==0?sg+'Начало. Первый ход — '+dsc(ml[0]):ix>=ml.length?'Готово: кубик собран.':sg+'Сделали '+ml[ix-1]+'. Дальше '+dsc(ml[ix]);if(ix<ml.length){if(lab)$('stat').textContent+='\n📖 '+lab;if(ex)$('stat').textContent+='\n'+ex}}
function step(d){if(d>0&&ix<ml.length){run(ml[ix]);ix++}else if(d<0&&ix>0){ix--;run(inv1(ml[ix]))}else return false;draw();return true}
function jump(i){stop();chain=chain.then(()=>{base();ml.slice(0,i).forEach(m=>go(m,true))});ix=i;step(1)}
$('bk').onclick=()=>{stop();step(-1)};$('fw').onclick=()=>{stop();step(1)};$('rs').onclick=()=>{stop();ix=0;chain=chain.then(base);draw()};
$('au').onclick=()=>{if(tm)return stop();if(ix>=ml.length){ix=0;chain=chain.then(base);draw()}$('au').textContent='■ Стоп';tm=setInterval(()=>{if(!step(1))stop()},700)};
$('sl').onclick=()=>{stop();if(stg.k=='cross')return newCross();const c=cur||stg.cases[0],A=["","U","U2","U'"],i=A[Math.random()*4|0],j=A[Math.random()*4|0],pre=[i,...inv(c.a),j].filter(Boolean);
ml=[...(j?[inv1(j)]:[]),...c.a.split(' '),...(i?[inv1(i)]:[])];ix=0;base=()=>{build();pre.forEach(m=>go(m,true))};chain=chain.then(base);draw()};
$('hd').onclick=()=>{hide=!hide;$('hd').classList.toggle('on',hide);hd()};$('inf').onclick=()=>$('ip').hidden=!$('ip').hidden;
btn('Свободный',()=>setMode(0),$('md'));btn('Обучение',()=>setMode(1),$('md'));btn('Тренировка',()=>setMode(2),$('md'));btn('Решить',()=>setMode(3),$('md'));btn('Таймер',()=>setMode(4),$('md'));
btn('Фридрих',()=>setMt(0),$('mt'));btn('Послойный',()=>setMt(1),$('mt'));mkSt();on($('mt'),$('mt').children[0]);
const um=m=>{hist.push(m);run(m)};
for(const m of["R","R'","U","U'","F","F'","L","L'","D","D'","B","B'","M","E","S"])btn(m,()=>um(m),$('mb'));
$('sf').onclick=()=>{hist=[];scr()};$('rf').onclick=()=>{hist=[];chain=chain.then(()=>build())};$('un').onclick=()=>{if(hist.length)run(inv1(hist.pop()))};
document.onkeydown=e=>{const k=e.key.toUpperCase();if(!lm&&k.length==1&&'RUFLDB'.includes(k))um(k+(e.shiftKey?"'":''))};
for(const k in CM){const b=btn('',()=>{pc=k;on($('pal'),b)},$('pal'));b.dataset.k=k;b.style.background=CM[k];b.style.color=/[BR]/.test(k)?'#fff':'#000';b.style.fontWeight='bold';if(k==pc)b.classList.add('on')}
{const b=btn('✕',()=>{pc='X';on($('pal'),b)},$('pal'));b.dataset.k='X';b.style.fontWeight='bold'}
let sd=0,mvd=0,tg=null,sm=0,lk=false;const SD=['U','F','R','B','L','D'],SN=['Верх','Перед','Право','Зад','Лево','Низ'],VW={U:[-80,0],F:[-12,-12],R:[-12,-102],B:[-12,168],L:[-12,78],D:[80,0]};
const cnt=c=>Object.values(net).flat().filter(v=>v==c).length,pop=t=>{$('pt').textContent=t;$('pp').style.display='flex'};$('po').onclick=()=>$('pp').style.display='none';
function inUI(v){lk=!v;$('inp').style.display=v?'':'none';$('sv').style.display=v?'':'none';$('cc').style.gridColumn=v?'':'1/-1'}
function pal(){[...$('pal').children].forEach(b=>{if(b.dataset.k!='X')b.textContent=9-cnt(b.dataset.k)})}
function side(d){sd=(sd+d+6)%6;sv(...VW[SD[sd]]);$('sn').textContent=SN[sd]+' '+(sd+1)+'/6'}
$('pv').onclick=()=>side(-1);$('nx').onclick=()=>side(1);
$('cc').onclick=()=>{stop();inUI(true);for(const k in C){net[k]=Array(9).fill(null);net[k][4]=C[k]}ml=[];ms=[];ls=[];ix=0;draw();chain=chain.then(nb);pal()};
function paint(f){if(lk)return;const k=f.dataset.k,id=ni(k,...f._c.i),er=pc=='X',v=er?null:pc;if(id==4||net[k][id]==v)return;if(!er&&cnt(pc)>=9)return pop('Этот цвет уже использован 9 раз. Больше 9 наклеек одного цвета быть не может. Выберите другой цвет или сотрите лишний кнопкой ✕.');
net[k][id]=v;f.dataset.c=er?'#555':CM[pc];f.style.background=f.dataset.c;if(ml.length){ml=[];ms=[];ls=[];ix=0;draw();chain=chain.then(nb)}pal()}
function swipe(f,dx,dy){const c=f._c,n=mv(c.M,N[f.dataset.k]).map(Math.round),a0=n.findIndex(v=>v),r=Math.PI/180,cx=Math.cos(rx*r),sx=Math.sin(rx*r),cy=Math.cos(ry*r),sy=Math.sin(ry*r),
V=mul([[1,0,0],[0,cx,-sx],[0,sx,cx]],[[cy,0,sy],[0,1,0],[-sy,0,cy]]);let best=0,bt=null;
for(let a=0;a<3;a++){if(a==a0)continue;for(const g of[1,-1]){const t=[0,0,0];t[a]=g;const s=mv(V,t),d=(s[0]*dx+s[1]*dy)/(Math.hypot(s[0],s[1])||1);if(d>best){best=d;bt=t}}}
if(!bt)return;const a=[0,1,2].find(i=>i!=a0&&!bt[i]),s=c.p[a],m=[s==1?'R':s==-1?'L':'M',s==-1?'U':s==1?'D':'E',s==1?'F':s==-1?'B':'S'][a],
p=c.p.map((v,i)=>v+n[i]*.5),w=mv(R90[MV[m][0]],p).map((q,i)=>q-p[i]);um(w[0]*bt[0]+w[1]*bt[1]+w[2]*bt[2]>0?m:m+"'")}
const cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],fc=v=>Object.keys(N).find(k=>N[k]+''==v+'');
function parse(){const hf={};for(const k in C)hf[net[k][4]]=k;const s=[];for(let x=-1;x<2;x++)for(let y=-1;y<2;y++)for(let z=-1;z<2;z++){const fs=[];
for(const k in N){const n=N[k];if((n[0]&&n[0]==x)||(n[1]&&n[1]==y)||(n[2]&&n[2]==z))fs.push([k,hf[net[k][ni(k,x,y,z)]]])}
if(fs.length<2){s.push({i:[x,y,z],p:[x,y,z],M:I});continue}const i=[0,0,0];fs.forEach(([k,h])=>N[h].forEach((v,a)=>i[a]+=v));
const H=fs.map(([k,h])=>N[h]),W=fs.map(([k,h])=>N[k]);if(H.length==2){H.push(cr(H[0],H[1]));W.push(cr(W[0],W[1]))}
s.push({i,p:[x,y,z],M:[0,1,2].map(r=>[0,1,2].map(c=>H.reduce((a,h,j)=>a+W[j][r]*h[c],0)))})}return s}
const mc={},MM=m=>mc[m]||(mc[m]=(()=>{const[f,Ls]=MV[m[0]],q=m[1],t=(q=="'"?-1:1)*(q=='2'?2:1)*Math.PI/2;return[ax(f),Ls,rt(f,t).map(r=>r.map(Math.round))]})()),
ap2=(s,m)=>{const[a,Ls,R]=MM(m);return s.map(c=>Ls.includes(c.p[a])?{i:c.i,p:mv(R,c.p),M:mul(R,c.M)}:c)},run2=(s,al)=>{for(const m of al)s=ap2(s,m);return s},
IS=JSON.stringify(I),z0=c=>c.i.filter(v=>!v).length,isI=c=>c.p+''==c.i+''&&(z0(c)==2||JSON.stringify(c.M)==IS),AUF=[[],['U'],['U2'],["U'"]],cy={F:'R',R:'B',B:'L',L:'F'},sp=a=>a.split(' ').filter(Boolean),
fm=(a,m)=>a.map(x=>{let f=x[0];for(let k=0;k<m;k++)f=cy[f]||f;return f+x.slice(1)}),
slotM=(x,z)=>{const A=[x>0?'R':'L',z>0?'F':'B'];for(let m=0;m<4;m++){let f='F',r='R';for(let k=0;k<m;k++){f=cy[f];r=cy[r]}if(A.includes(f)&&A.includes(r))return m}},
fd=(s,i)=>s.find(c=>c.i+''==i+''),up=c=>c.M[1][1]==1,
msr=(s,al,gf,md)=>{const g0=gf(s);if(g0)return g0;const go=(s,d,p)=>{for(const u of AUF)for(const a of al){if(!a.length&&!u.length)continue;const q=[...u,...a],t=run2(s,q),g=gf(t);if(g)return[...p,...q,...g];if(d>1){const r=go(t,d-1,[...p,...q]);if(r)return r}}return null};for(let d=1;d<=md;d++){const r=go(s,d,[]);if(r)return r}return null},
gU=f=>s=>f(s)?[]:null,gP=f=>s=>{for(let v=0;v<4;v++)if(f(run2(s,AUF[v])))return AUF[v];return null},
R4="R U R' U'",RA="U R U' R' U' F' U F",LA="U' L' U L U F U' F'";
function solveAll(s0,meth){let s=s0;const out=[],add=(n,m,l,k)=>{m.forEach(x=>out.push([n,x,l||'',k||0]));s=run2(s,m)},
KN=[];for(const g of D)for(const c of g.cases)KN.push([c.n,sp(c.a)]);KN.sort((a,b)=>b[1].length-a[1].length);
const seg=(n,r)=>{let i=0;while(i<r.length){let h=null;for(const[nm,al]of KN)if(i+al.length<=r.length&&al.every((x,j)=>r[i+j]==x)){h=[nm,al];break}
 if(h){add(n,r.slice(i,i+h[1].length),h[0]+': '+h[1].join(' '),1);i+=h[1].length}else{add(n,[r[i]],/^U/.test(r[i])?'Доворот верхнего слоя (U), чтобы поставить случай под формулу':'');i++}}},
lb=(n,m,t)=>add(n,m,t+': '+m.join(' '));add('Крест',crossSolve(s),'Крест: перебор ходов до нужного положения');
const pcs=(y,zz)=>s.filter(c=>c.i[1]==y&&z0(c)==zz).map(c=>c.i);
if(meth==2){const N1='Белые углы';for(const hi of pcs(1,0)){let g=0;while(!isI(fd(s,hi))&&g++<20){const c=fd(s,hi);
 if(c.p[1]==1)lb(N1,fm(sp(R4),slotM(c.p[0],c.p[2])),'Вытащить угол вниз правой формулой');else{let k=0;while(!(fd(s,hi).p[0]==hi[0]&&fd(s,hi).p[2]==hi[2])&&k++<4)add(N1,['U'],'Доворот верхнего слоя (U): угол встаёт над своим местом');const m=slotM(hi[0],hi[2]);let r=0;while(!isI(fd(s,hi))&&r++<6)lb(N1,fm(sp(R4),m),'Правая формула (повторять, пока угол не встанет)')}}}
 const N2='Второй слой';for(let g=0;g<40;g++){const E=s.filter(c=>c.i[1]==0&&z0(c)==1&&!isI(c));if(!E.length)break;const u=E.find(c=>c.p[1]==-1);
 if(u){const hx=[u.i[0],0,0],hz=[0,0,u.i[2]],[h1,tp]=mv(u.M,hx)[1]?[hz,hx]:[hx,hz];let k=0;while(mv(fd(s,u.i).M,h1)+''!=h1+''&&k++<4)add(N2,['U'],'Доворот верхнего слоя (U): цвет ребра совпадает с центром');
  const m=[0,1,2,3].find(m=>fm(['F'],m)[0]==fc(h1));{const q=fm(sp(fm(['R'],m)[0]==fc(tp)?RA:LA),m);lb(N2,q,'Ребро во второй слой '+(fm(['R'],m)[0]==fc(tp)?'вправо':'влево'))}}
 else lb(N2,fm(sp(RA),slotM(E[0].p[0],E[0].p[2])),'Вытащить застрявшее ребро')}
 const ed=s=>s.filter(c=>c.i[1]==-1&&z0(c)==1),co=s=>s.filter(c=>c.i[1]==-1&&z0(c)==0),T="R U R' U' R' F R2 U' R' U' R U R' F'",A="R' F R' B2 R F' R' B2 R2",
 st=[['Жёлтый крест',[sp("F R U R' U' F'")],gU(s=>ed(s).every(up)),4],['Жёлтые углы',[sp("R U R' U R U2 R'"),sp("R U2 R' U' R U' R'")],gU(s=>co(s).every(up)),5],
 ['Углы по местам',[sp(A),inv(A),sp(T)],gP(s=>co(s).every(c=>c.p+''==c.i+'')),3],['Рёбра по местам',SOL.pll.filter(a=>/^(R U' R U|R2 U R U|M)/.test(a)).map(sp),gP(s=>s.every(isI)),3]];
 for(const[n,al,gf,d]of st){const r=msr(s,al,gf,d);if(r)seg(n,r)}}
else{const F=SOL.f2l,done=[],PF=["R U R'","R U' R'","F' U F","F' U' F","R U2 R'","F' U2 F"];for(const hc of pcs(1,0)){const he=[hc[0],0,hc[2]],m=slotM(hc[0],hc[2]),need=[...s.filter(c=>c.i[1]==1&&z0(c)==1).map(c=>c.i),...done],ok=t=>need.every(i=>isI(fd(t,i)))&&isI(fd(t,hc))&&isI(fd(t,he)),
 best=pf=>{let b=null;for(const p of pf)for(const u of AUF)for(const a of F){const q=[...fm(sp(p),m),...u,...fm(sp(a),m)];if(b&&q.length>=b.length)continue;if(ok(run2(s,q)))b=q}return b};
 for(let g=0;g<16&&!ok(s);g++){const c=fd(s,hc),e=fd(s,he),oc=c.p[1]==1&&(c.p[0]!=hc[0]||c.p[2]!=hc[2]),oe=e.p[1]==0&&(e.p[0]!=he[0]||e.p[2]!=he[2]);
  if(oc){lb('F2L',fm(sp(R4),slotM(c.p[0],c.p[2])),'Вывести угол из слота');continue}if(oe){lb('F2L',fm(sp(R4),slotM(e.p[0],e.p[2])),'Вывести ребро из слота');continue}
  const b=best([''])||best(PF);if(b){lb('F2L',b,'Пара угол+ребро в слот (случай F2L)');break}lb('F2L',fm(sp(R4),m),'Вытащить пару и попробовать снова')}
 done.push(hc,he)}
 let r=msr(s,SOL.oll.map(sp),gU(s=>s.filter(c=>c.i[1]==-1&&z0(c)<2).every(up)),2);if(r)seg('OLL',r);
 r=msr(s,SOL.pll.map(sp),gP(s=>s.every(isI)),2);if(r)seg('PLL',r)}
return out}
$('sv').onclick=async()=>{const K='URFDLB'.split('');if(K.some(k=>net[k].includes(null)))return pop('Закрасьте все наклейки на всех 6 сторонах. Переключайте стороны кнопками «Далее» и «Назад».');
const m={};K.forEach(k=>m[net[k][4]]=k);
try{const r=await(await fetch('/solve?f='+K.map(k=>net[k].map(v=>m[v]).join('')).join(''))).json();if(r.error)return pop(r.error);
let a=r.moves.split(' ').filter(Boolean),n=[],l=[],pn='';if(!a.length)return pop('Куб уже собран: ходы не нужны.');
if(sm){try{const s=parse(),o=solveAll(s,sm);if(run2(s,o.map(x=>x[1])).every(isI)){a=o.map(x=>x[1]);n=o.map(x=>x[0]);l=o.map(x=>x[2]);const pl=[];o.forEach(x=>{let g=pl[pl.length-1];if(!g||g[0]!=x[0]){g=[x[0],0,[]];pl.push(g)}g[1]++;if(x[3]){const nm=x[2].split(':')[0];if(!g[2].includes(nm))g[2].push(nm)}});pn='План сборки:\n'+pl.map(g=>g[0]+': '+g[1]+' ход.'+(g[2].length?' ('+g[2].join(', ')+')':'')).join('\n')+'\nВсего ходов: '+o.length+'. Дальше пошагово: на каждом шаге видно формулу и её название.'}else pop('Этим способом решить не вышло, показываю стандартное решение.')}catch(e){pop('Этим способом решить не вышло, показываю стандартное решение.')}}
ml=a;ms=n;ls=l;ix=0;base=nb;chain=chain.then(base);draw();inUI(false);if(pn)pop(pn)}catch(e){pop('Нет связи с сервером. Запущен ли rubik_fridrich.py?')}};
[['Стандарт (кратко)'],['Фридрих'],['Послойный']].forEach(([t],i)=>{const b=btn(t,()=>{sm=i;on($('sm'),b)},$('sm'));if(!i)b.classList.add('on')});
const view=()=>cube.style.transform=`rotateX(${rx}deg) rotateY(${ry}deg)`,sv=(a,b)=>{cube.style.transition='transform .5s';rx=a;ry=b;view();setTimeout(()=>cube.style.transition='',550)};
$('vt').onclick=()=>sv(-78,-20);$('vn').onclick=()=>sv(-25,-35);
sc.onpointerdown=e=>{dr=[e.clientX,e.clientY];mvd=0;tg=e.target.dataset&&e.target.dataset.o?e.target:null;sc.setPointerCapture(e.pointerId)};
sc.onpointermove=e=>{if(!dr)return;const dx=e.clientX-dr[0],dy=e.clientY-dr[1];mvd+=Math.abs(e.movementX||0)+Math.abs(e.movementY||0);if(lm==0&&tg)return;ry+=dx*.6;rx-=dy*.6;dr=[e.clientX,e.clientY];view()};
sc.onpointerup=e=>{if(!dr)return;const dx=e.clientX-dr[0],dy=e.clientY-dr[1];if(tg&&lm==0&&Math.hypot(dx,dy)>14)swipe(tg,dx,dy);else if(tg&&lm==3&&mvd<8)paint(tg);dr=null;tg=null};

// ===== Тренировка =====
const TRAIN_LV = [
  {id:'cross', n:'Крест', tip:'Соберите белый крест внизу.'},
  {id:'f2l1', n:'F2L (1 пара)', tip:'Крест и три пары готовы. Вставьте одну пару угол+ребро.'},
  {id:'f2l4', n:'F2L (все 4)', tip:'Крест готов. Соберите все 4 пары (подсказка — длинная).'},
  {id:'oll', n:'OLL', tip:'Два нижних слоя собраны. Сделайте верх полностью жёлтым.'},
  {id:'pll', n:'PLL', tip:'Верх жёлтый. Расставьте углы и рёбра по местам.'},
  {id:'last', n:'Последний слой', tip:'Два слоя готовы. OLL + PLL подряд.'},
];
let trLv = 0, trSol = [];
function initTrain(){
  $('st').innerHTML='';$('gr').innerHTML='';$('cl').innerHTML='';$('tx').textContent='';
  const box=$('trlv');box.innerHTML='';
  TRAIN_LV.forEach((lv,i)=>{const b=btn(lv.n,()=>{trLv=i;on(box,b);$('trinfo').textContent=lv.tip;genTrain()},box);if(i===trLv)b.classList.add('on')});
  $('trinfo').textContent=TRAIN_LV[trLv].tip;
  genTrain();
}
function genTrain(){
  stop();ml=[];ms=[];ls=[];ix=0;
  const lv=TRAIN_LV[trLv].id,A=["","U","U2","U'"],auf=()=>A[Math.random()*4|0],
  pick=a=>sp(a[Math.random()*a.length|0]),
  f2=()=>[...sp(auf()),...fm(pick(SOL.f2l),Math.random()*4|0)];
  let sol=[];   // ходы, которые решают позицию (они же подсказка); позиция = обратные ходы
  if(lv==='cross'){
    const s=rnd(30);base=()=>{build();s.forEach(m=>go(m,true))};trSol=null;
  }else{
    if(lv==='f2l1')sol=f2();
    else if(lv==='f2l4')sol=[...f2(),...f2(),...f2(),...f2()];
    else if(lv==='oll')sol=[...sp(auf()),...pick(SOL.oll)];
    else if(lv==='pll')sol=[...pick(SOL.pll),...sp(auf())];
    else sol=[...pick(SOL.oll),...pick(SOL.pll),...sp(auf())];
    trSol=sol;const sc=inv(sol.join(' '));base=()=>{build();sc.forEach(m=>go(m,true))};
  }
  chain=chain.then(base).then(()=>{if(lv==='cross')trSol=crossSolve(cs);ml=[];ix=0;draw();
    $('stat').textContent='Соберите этап «'+TRAIN_LV[trLv].n+'». Кнопка «Подсказка» покажет ходы.'});
}
$('trgen')&&($('trgen').onclick=()=>genTrain());
$('trhint')&&($('trhint').onclick=()=>{if(!trSol||!trSol.length)return;stop();ml=trSol.slice();ix=0;chain=chain.then(base);draw()});

// ===== Таймер (вкладка для настоящего кубика) =====
{const d=$('tmd'),b=$('tmb'),h=$('tmh');let ph=0,t0=0,iv=0,res=[];
const fmt=ms=>{const s=ms/1000;return s>=60?Math.floor(s/60)+':'+(s%60).toFixed(2).padStart(5,'0'):s.toFixed(2)},
off=()=>{clearInterval(iv);iv=0},
list=()=>{h.textContent=res.length?'Лучшее: '+fmt(Math.min(...res))+'\nПоследние: '+res.slice(-5).reverse().map(fmt).join(' · '):'';h.style.whiteSpace='pre-line'},
solve=()=>{off();ph=2;t0=performance.now();d.style.color='#6fb0ff';b.textContent='Стоп';iv=setInterval(()=>{d.textContent=fmt(performance.now()-t0)},30)},
reset=()=>{off();ph=0;d.textContent='0.00';d.style.color='';b.textContent='Старт'};
b.onclick=()=>{
 if(ph==0){ph=1;t0=performance.now();b.textContent='Начать сборку';d.textContent='15';d.style.color='#fd0';
  iv=setInterval(()=>{const left=15-(performance.now()-t0)/1000;if(left<=0)return solve();d.textContent=Math.ceil(left);d.style.color=left<=3?'#f55':'#fd0'},100)}
 else if(ph==1)solve();
 else{off();const t=performance.now()-t0;d.textContent=fmt(t);d.style.color='#6fb0ff';ph=0;b.textContent='Старт';res.push(t);list()}};
$('tmx').onclick=reset;$('tmc').onclick=()=>{res=[];list()}}

build();view();setMode(0);
</script></body></html>"""

PAGE = None
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        ct = "text/html; charset=utf-8"; d = PAGE
        if self.path.startswith("/solve"):
            ct = "application/json"
            try:
                import kociemba
                r = {"moves": kociemba.solve(self.path.split("f=")[1])}
            except ImportError: r = {"error": "Нужен пакет: pip install kociemba"}
            except Exception: r = {"error": "Такой кубик получить поворотами нельзя. Проверьте цвета: возможно, где-то перепутан цвет угла или ребра."}
            d = json.dumps(r, ensure_ascii=False).encode("utf-8")
        self.send_response(200); self.send_header("Content-Type",ct); self.send_header("Content-Length",str(len(d))); self.end_headers(); self.wfile.write(d)
    def log_message(self,*a): pass

if __name__ == "__main__":
    if "--check" in sys.argv: check(); sys.exit()
    PAGE = HTML.replace("__DATA__", json.dumps({'st':build(),'sol':SOL}, ensure_ascii=False)).encode("utf-8")
    PORT = 8000; url = f"http://localhost:{PORT}"
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H)
    print("Открой в браузере:", url, "(Ctrl+C — стоп)")
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try: srv.serve_forever()
    except KeyboardInterrupt: print("\nОстановлено")
