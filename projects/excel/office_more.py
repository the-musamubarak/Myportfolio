"""Tests for the last four workbooks. Each works the answers out again from the tidy data and compares. Used by office.py."""
import datetime as dt
import json
import math
import statistics as st

day = dt.date.fromisoformat


def loans(o):
    T = json.load(open(f'{o.out}/loans-truth.json')); rep = day(T['report']); X = []
    for no, br, pr, d, amt, term, rate, paid in T['loans']:
        d = day(d); el = (rep.year - d.year) * 12 + rep.month - d.month - (rep.day < d.day); total = math.floor(amt * (1 + rate * term / 12) + .5 + 1e-9); inst = math.floor(total / term + .5)
        due = total if el >= term else inst * el; behind = max(0, due - paid); run = paid < total; late = math.ceil(round(behind / inst, 3)) * 30 if run else 0; owed = math.floor(amt * (1 - paid / total) + .5) if run else 0
        size = 'Under 200k' if amt < 2e5 else '200k to 499k' if amt < 5e5 else '500k to 999k' if amt < 1e6 else '1m and over'; k = 0 if late == 0 else min(4, late // 30)
        X.append(dict(no=no, br=br, pr=pr, q=f'{d.year} Q{(d.month + 2) // 3}', amt=amt, paid=paid, due=due, behind=behind, run=run, late=late, owed=owed, size=size, k=k, risk=owed if late > 30 else 0, keep=owed * (.01, .05, .25, .5, 1)[k]))
    S = lambda v, f: sum(x[f] for x in v); share = lambda v: S(v, 'risk') / S(v, 'owed') if S(v, 'owed') else 0
    for br, pr, by in (('All', 'All', 'Branch'), ('Bauchi', 'All', 'Loan type'), ('All', 'Farm loan', 'Loan size'), ('Kano', 'Market trader loan', 'Branch'), ('Abuja', 'School fees loan', 'Loan size')):
        o.setcells(C5=br, K5=pr, S5=by); w = f'{br} {pr}'; V = [x for x in X if br in ('All', x['br']) and pr in ('All', x['pr'])]
        for a, v in (('B8', S(V, 'owed')), ('F8', share(V)), ('J8', S(V, 'keep')), ('N8', 1 - S(V, 'behind') / S(V, 'due')), ('R8', S(V, 'amt')), ('V8', st.median(x['amt'] for x in V))): o.check(f'{w} {a}', o.val(o.D, a), v)
        for i in range(5): o.check(f'{w} age {i}', o.val(o.M, f'B{21 + i}'), S([x for x in V if x['run'] and x['k'] == i], 'owed'))
        for i in range(8): q = o.val(o.M, f'A{33 + i}'); v = [x for x in V if x['q'] == q]; o.check(f'{w} {q}', o.val(o.M, f'D{33 + i}'), S(v, 'risk') / S(v, 'amt') if v else 0)
        f = {'Branch': 'br', 'Loan type': 'pr', 'Loan size': 'size'}[by]; got = []
        for i in range(5):
            g = o.val(o.M, f'J{33 + i}')
            if g: got.append(o.val(o.M, f'K{33 + i}')); o.check(f'{w} {g}', got[-1], share([x for x in V if x[f] == g]))
        o.check(w + ' sorted', got == sorted(got, reverse=True), True); top = sorted((x for x in V if x['risk']), key=lambda x: -x['risk'])
        for i in range(8): o.check(f'{w} first {i}', o.val(o.M, f'F{60 + i}'), top[i]['owed'] if i < len(top) else '')
        for i in range(min(8, len(top))): no = o.val(o.M, f'A{60 + i}'); z = next(x for x in X if x['no'] == no); o.check(f'{w} days {i}', o.val(o.M, f'H{60 + i}'), z['late'])
        for i in range(5):
            for c in 'BCDEF': bb, pp = o.val(o.M, f'{c}44'), o.val(o.M, f'A{45 + i}'); v = [x for x in X if x['br'] == bb and x['pr'] == pp]; o.check('heat', o.val(o.M, f'{c}{45 + i}'), share(v) if S(v, 'owed') else '-')
    big = sorted((x['owed'] for x in X), reverse=True); o.check('largest 50', o.val(o.M, 'B54'), sum(big[:50]) / sum(big)); o.check('twice', o.val(o.M, 'B57'), T['twice'])
    c = o.S.getByName('Loan Calculator'); r, n = .28 / 12, 12; pay = 5e5 * r / (1 - (1 + r) ** -n); o.check('payment', o.val(c, 'B8'), pay); o.check('ends at zero', abs(o.val(c, 'E24')) < .01, True); o.pivots(3)


def delivery(o):
    T = json.load(open(f'{o.out}/delivery-truth.json')); X = []
    for no, s, p, a, rt, ca, kg, cost, why in T['orders']:
        s = day(s); late = max(0, (day(a) - day(p)).days) if a else 0
        X.append(dict(s=s, m=s.month, q=f'Q{(s.month + 2) // 3}', d=s.weekday(), rt=rt, ca=ca, cost=cost, back=a is None, late=late, why=why, km=T['km'][rt], ref=late * T['refund']))
    S = lambda v, f: sum(x[f] for x in v); done = lambda v: [x for x in v if not x['back']]
    on = lambda v: sum(x['late'] == 0 for x in done(v)) / len(done(v)) if done(v) else None; delay = lambda v: st.mean([x['late'] for x in v if x['late']]) if any(x['late'] for x in v) else 0; km = lambda v: S(v, 'cost') / S(v, 'km') if v else 0; back = lambda v: S(v, 'back') / len(v) if v else 0
    for rt, ca, q in (('All', 'All', 'All'), ('Abuja to Lagos', 'All', 'Q3'), ('All', 'Partner B', 'Q4'), ('Abuja to Yola', 'Partner C', 'All'), ('All', 'Company trucks', 'All')):
        o.setcells(C5=rt, K5=ca, S5=q); w = f'{rt} {ca} {q}'; f = lambda r=rt, c=ca, u=q: [x for x in X if r in ('All', x['rt']) and c in ('All', x['ca']) and u in ('All', x['q'])]; V = f()
        for a, v in (('B8', on(V)), ('F8', len(V)), ('J8', delay(V)), ('N8', S(V, 'cost') / len(V)), ('R8', S(V, 'ref')), ('V8', back(V))): o.check(f'{w} {a}', o.val(o.D, a), v)
        for i in range(12): v = [x for x in V if x['m'] == i + 1]; o.check(f'{w} month {i}', o.val(o.M, f'D{24 + i}'), on(v)); o.check(f'{w} month refunds {i}', o.val(o.M, f'G{24 + i}'), S(v, 'ref'))
        got = []
        for i in range(8):
            r = o.val(o.M, f'K{24 + i}'); v = f(r=r); got.append(on(v))
            for c, z in zip('LMNOPQ', (len(v), on(v), delay(v), km(v), S(v, 'ref'), back(v))): o.check(f'{w} {r} {c}', o.val(o.M, f'{c}{24 + i}'), z)
        got = [9 if g is None else g for g in got]; o.check(w + ' sorted', all(a <= b + 1e-6 for a, b in zip(got, got[1:])), True)
        for i in range(7): y = o.val(o.M, f'S{24 + i}'); o.check(f'{w} {y}', o.val(o.M, f'T{24 + i}'), sum(x['why'] == y for x in V))
        for i in range(4): c = o.val(o.M, f'A{41 + i}'); v = f(c=c); o.check(f'{w} {c}', o.val(o.M, f'C{41 + i}'), on(v)); o.check(f'{w} {c} km', o.val(o.M, f'E{41 + i}'), (S(v, 'cost') + S(v, 'ref')) / S(v, 'km') if v else 0)
        for i in range(6): o.check(f'{w} day {i}', o.val(o.M, f'H{41 + i}'), on([x for x in V if x['d'] == i]))
    o.check('twice', o.val(o.M, 'B18'), T['twice']); o.check('wrong dates', o.val(o.M, 'B19'), T['wrong']); o.pivots(3)


def school(o):
    T = json.load(open(f'{o.out}/school-truth.json')); X = [(a, c, s, t, x + y) for a, c, s, t, x, y in T['scores'] if y is not None]; CL = sorted({x[1] for x in X}, key=lambda c: (c[0], c)); TERM = ['First', 'Second', 'Third']
    names = [x[0] for x in dict.fromkeys((a, c) for a, c, *_ in T['attend'])]; klass = {a: c for a, c, *_ in T['attend']}
    grade = lambda x: next(g for g, m in (('A1', 75), ('B2', 70), ('B3', 65), ('C4', 60), ('C5', 55), ('C6', 50), ('D7', 45), ('E8', 40), ('F9', 0)) if x >= m)
    for cl, t, who in (('All', 'Third', names[89]), ('SS 1', 'First', names[3]), ('JSS 3', 'Second', names[-1]), ('SS 3', 'Third', names[60])):
        o.setcells(C5=cl, K5=t, S5=who); w = f'{cl} {t}'; V = [x for x in X if x[3] == t and cl in ('All', x[1])]
        def student(t):
            A = {a: p / d for a, c, t_, d, p in T['attend'] if t_ == t}; by = {}
            for x in X:
                if x[3] == t: by.setdefault(x[0], []).append(x[4])
            return {a: (st.mean(by[a]), sum(z < 50 for z in by[a]), A[a]) for a in names}
        B = student(t); shown = [a for a in names if cl in ('All', klass[a])]; need = lambda b: b[0] < 50 or b[1] >= 3
        att = [z for z in T['attend'] if z[2] == t and cl in ('All', z[1])]
        for a, v in (('B8', st.mean(x[4] for x in V)), ('F8', sum(x[4] >= 50 for x in V) / len(V)), ('J8', sum(need(B[a]) for a in shown)), ('N8', sum(z[4] for z in att) / sum(z[3] for z in att)), ('R8', sum(x[4] >= 65 for x in V) / len(V))): o.check(f'{w} {a}', o.val(o.D, a), v)
        o.check(w + ' correlation', o.val(o.M, 'B16'), st.correlation([B[a][2] for a in shown], [B[a][0] for a in shown]), 1e-5)
        for i, u in enumerate(TERM): Z = student(u); o.check(f'{w} need help {u}', o.val(o.M, f'D{20 + i}'), sum(need(Z[a]) for a in shown))
        got = []
        for i in range(6): s = o.val(o.M, f'K{27 + i}'); got.append(o.val(o.M, f'L{27 + i}')); o.check(f'{w} {s}', got[-1], st.mean(x[4] for x in V if x[2] == s), 1e-5)
        o.check(w + ' sorted', got == sorted(got), True)
        for i in range(9): g = o.val(o.M, f'A{38 + i}'); o.check(f'{w} {g}', o.val(o.M, f'B{38 + i}'), sum(grade(x[4]) == g for x in V))
        low = sorted((B[a][0], a) for a in shown if need(B[a]))
        for i in range(8): o.check(f'{w} help {i}', o.val(o.M, f'R{27 + i}'), low[i][0] if i < len(low) else '')
        for i, c in enumerate(['JSS 1', 'JSS 2', 'JSS 3', 'SS 1', 'SS 2', 'SS 3']):
            for col in 'BCDEFG': s = o.val(o.M, f'{col}49'); o.check(f'{w} {c} {s}', o.val(o.M, f'{col}{50 + i}'), st.mean(x[4] for x in X if x[3] == t and x[1] == c and x[2] == s))
            for col, u in zip('BCD', TERM): o.check(f'{w} {c} {u}', o.val(o.M, f'{col}{60 + i}'), st.mean(x[4] for x in X if x[3] == u and x[1] == c))
        o.check(who + ' average', o.val(o.M, 'B27'), B[who][0]); o.check(who + ' place', o.val(o.M, 'B28'), f'{sum(B[a][0] > B[who][0] + 1e-9 for a in names if klass[a] == klass[who]) + 1} of {sum(klass[a] == klass[who] for a in names)}'); o.check(who + ' failed', o.val(o.M, 'B29'), B[who][1])
        for i in range(6): s = o.val(o.M, f'D{27 + i}'); z = [x[4] for x in X if x[0] == who and x[3] == t and x[2] == s]; o.check(f'{who} {s}', o.val(o.M, f'F{27 + i}'), z[0] if z else None)
    o.check('twice', o.val(o.M, 'B68'), T['twice']); o.check('wrong marks', o.val(o.M, 'B69'), T['wrong']); o.pivots(3)


def clinic(o):
    T = json.load(open(f'{o.out}/clinic-truth.json')); MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    X = [dict(d=day(d), dep=dep, h=a // 60, w=None if s is None else s - a, st=None if s is None else e - s) for _, d, dep, a, s, e, _ in T['visits']]
    med = lambda v, k='w': st.median(x[k] for x in v if x['w'] is not None) if any(x['w'] is not None for x in v) else None
    def p90(v): z = sorted(x['w'] for x in v if x['w'] is not None); k = .9 * (len(z) - 1); i = int(k); return z[i] + (z[min(i + 1, len(z) - 1)] - z[i]) * (k - i)
    gone = lambda v: sum(x['w'] is None for x in v) / len(v) if v else 0; ok = lambda v: sum(x['w'] is not None and x['w'] <= 60 for x in v) / sum(x['w'] is not None for x in v)
    for dep, m in (('All', 'All'), ('General', 'Aug'), ('Child health', 'All'), ('All', 'Dec'), ('Laboratory', 'Mar')):
        o.setcells(C5=dep, K5=m); w = f'{dep} {m}'; f = lambda q=dep, u=m: [x for x in X if q in ('All', x['dep']) and u in ('All', MON[x['d'].month - 1])]; V = f()
        for a, v in (('B8', med(V)), ('F8', ok(V)), ('J8', p90(V)), ('N8', len(V)), ('R8', gone(V)), ('V8', med(V, 'st'))): o.check(f'{w} {a}', o.val(o.D, a), v)
        days = {x['d'] for x in f('All')}; o.check(w + ' a day', o.val(o.M, 'B11'), len(V) / len(days)); top = (0, 0, 0)
        for i in range(6):
            nd = sum(z.weekday() == i for z in days)
            for j, c in enumerate('BCDEFGHIJ'): v = sum(x['d'].weekday() == i and x['h'] == 8 + j for x in V) / nd; o.check(f'{w} heat {i} {c}', o.val(o.M, f'{c}{40 + i}'), v); top = (v, i, j) if v > top[0] + 1e-9 else top
        o.check(w + ' busiest', (o.val(o.M, 'B16'), o.val(o.M, 'B17')) == (['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'][top[1]], f'{8 + top[2]:02d}'), True)
        for j, c in enumerate('BCDEFGHIJ'): v = [x for x in V if x['h'] == 8 + j]; o.check(f'{w} hour {j}', o.val(o.M, f'{c}50'), med(v)); o.check(f'{w} left {j}', o.val(o.M, f'{c}51'), gone(v))
        for i in range(12): v = f(u=MON[i]); o.check(f'{w} month {i}', o.val(o.M, f'C{24 + i}'), med(v)); o.check(f'{w} visits {i}', o.val(o.M, f'H{24 + i}'), len(v) / len({x['d'] for x in f('All', MON[i])}))
        for i, (a, z) in enumerate(((0, 15), (16, 30), (31, 60), (61, 90), (91, 120), (121, 9999))): o.check(f'{w} wait {a}', o.val(o.M, f'N{40 + i}'), sum(x['w'] is not None and a <= x['w'] <= z for x in V))
        got = []
        for i in range(7):
            q = o.val(o.M, f'L{24 + i}'); v = f('All' if i == 6 else q); got.append(med(v))
            for c, z in zip('MNOPQR', (len(v), med(v), p90(v), ok(v), med(v, 'st'), gone(v))): o.check(f'{w} {q} {c}', o.val(o.M, f'{c}{24 + i}'), z)
        o.check(w + ' sorted', got[:6] == sorted(got[:6], reverse=True), True)
        s = [x for x in V if x['w'] is not None]; am, pm = [x['w'] for x in s if x['h'] < 11], [x['w'] for x in s if x['h'] >= 13]; mv = math.floor(len(am) * .2 + .5); o.check(w + ' what if', o.val(o.M, 'B58'), mv * (st.mean(am) - st.mean(pm)) / 60, 1e-5)
    o.check('twice', o.val(o.M, 'B60'), T['twice']); o.check('wrong times', o.val(o.M, 'B61'), T['wrong']); o.pivots(3)
