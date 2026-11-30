"""M5-E: M5-B rules (simulation repo, unchanged) on measured Guangdong data vs observed failures.
Plan: m5e_plan.md. Usage: python run_m5e.py <dir with extracted zips> [outdir]"""
import sys, json, glob, numpy as np, pandas as pd
R = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
# --- constants copied from module_4_motion_model.py / M3 ---
TH_CRIT, TH_MAX, TAU = 0.18, 0.45, 8.0
U_ON, U_FULL, LAG = 0.5, 3.2, 2.0
D_ON, D_OFF, S_ON, S_OFF, WET, PRESS, DWELL = 0.25, 0.15, 0.75, 0.60, 0.01, 0.05, 2.0
ORDER = ["STABLE", "WATER_ACCUMULATION", "DEFORMATION", "SLIDING"]

def cand(cur, a, w, u, r):
    wet = r > 0 or w > WET or u >= PRESS
    dry = r <= 0 and w <= WET and u < PRESS
    if cur == "STABLE": return "WATER_ACCUMULATION" if wet else cur
    if cur == "WATER_ACCUMULATION":
        if a >= D_ON: return "DEFORMATION"
        return "STABLE" if dry else cur
    if cur == "DEFORMATION":
        if a >= S_ON: return "SLIDING"
        return "WATER_ACCUMULATION" if a < D_OFF else cur
    return "DEFORMATION" if a < S_OFF else cur

def m5b(a, w, u, r):
    cur, pend, dur, out = "STABLE", None, 0.0, ["STABLE"]
    for i in range(1, len(a)):
        c = cand(cur, a[i], w[i], u[i], r[i])
        if c == cur: pend, dur = None, 0.0
        else:
            if c != pend: pend, dur = c, 0.0
            dur += 1.0
            if dur + 1e-12 >= DWELL: cur, pend, dur = c, None, 0.0
        out.append(cur)
    return np.array([ORDER.index(s) for s in out])

def c2(u, on=U_ON, full=U_FULL):
    d = np.clip((u - on)/(full - on), 0, 1); a = np.zeros_like(d); al = 1 - np.exp(-1/LAG)
    for i in range(1, len(d)): a[i] = a[i-1] + al*(d[i] - a[i-1])
    return a

def sensors(test):
    if test == 'T1':
        g = R+'/01_Granite_slope/01_Data/0_Sensors/'
        v = pd.read_csv(g+'VWC&EP_gr/Gr_medifilt_vwcdata10hz.csv', header=None).values; vf = 600
        p = pd.read_csv(g+'PWP_gr/Gr_meanfilt_pwpdata_0.1hz.csv', header=None).values
    else:
        s = R+'/02_Sandstone_Slope/02_sanstone_Data/0_Sensors/'
        v = pd.read_csv(s+'VWC&EP_Ss/Sandstone_data_vwc_mean(1hz).csv', header=None).values; vf = 60
        p = pd.read_csv(s+'PWP_Ss/Ss_meanfilt_pwpdata_0.1hz.csv', header=None).values[:, [0, 2, 1, 3, 4]]
    n = min(len(v)//vf, len(p)//6)
    V = v[:n*vf].reshape(n, vf, 5).mean(1)/100; P = p[:n*6].reshape(n, 6, 5).mean(1)
    return V, P

def events(test):
    files = glob.glob(R+('/01_Granite_slope/01_Data/CRP/*.csv' if test == 'T1' else '/02_Sandstone_Slope/02_sanstone_Data/CRP/*/displacements.csv'))
    c = []
    for f in files:
        d = pd.read_csv(f); t = d.iloc[:, 0].values/60; m = d.iloc[:, 1:]
        nan = m.isna().sum(axis=1).values; mx = m.max(axis=1).values
        for i in range(1, len(t)):
            if nan[i] > nan[i-1] or mx[i] - mx[i-1] > 2.0: c.append(t[i])
    c = sorted(c); ev = []
    for x in c:
        if not ev or x - ev[-1][-1] > 3: ev.append([x])
        else: ev[-1].append(x)
    return [round(e[0], 1) for e in ev]

def run(test, on=U_ON, full=U_FULL):
    V, P = sensors(test); n = len(V); r = np.full(n, 50.0); states = []
    for k in range(5):
        th = V[:, k]; thd = np.zeros(n); thd[0] = th[0]
        for i in range(1, n): thd[i] = thd[i-1] + (th[i-1] - thd[i-1])/TAU
        w = np.clip((thd - TH_CRIT)/(TH_MAX - TH_CRIT), 0, 1); u = np.maximum(P[:, k], 0)
        states.append(m5b(c2(u, on, full), w, u, r))
    S = np.array(states); return S, S.max(0), P

res = {}; rows = []
for test in ['T1', 'T2']:
    S, slope, P = run(test); n = len(slope); ev = [e for e in events(test) if e <= n - 1]
    first = {f'{k+1}#': {ORDER[s]: (int(np.argmax(S[k] >= s)) if (S[k] >= s).any() else None) for s in range(1, 4)} for k in range(5)}
    det = []
    for e in ev:
        lo = max(0, int(np.ceil(e - 30))); hi = int(np.floor(e)); win = slope[lo:hi+1] >= 2
        det.append(dict(event_min=e, detected=bool(win.any()), lead_min=round(e - (lo + int(np.argmax(win))), 1) if win.any() else None,
                        max_state_in_window=ORDER[int(slope[lo:hi+1].max())]))
    fa = sum(1 for i in range(n) if slope[i] >= 2 and not any(0 <= e - i <= 30 for e in ev))
    res[test] = dict(events=det, first_entry_min=first, max_u_kpa=[round(float(x), 2) for x in P.max(0)], false_alarm_minutes=fa,
                     slope_max_state=ORDER[int(slope.max())])
    for k1 in [0.25, 0.5, 1.0, 1.5]:
        for k2 in [2.0, 3.2, 4.0]:
            _, sl, _ = run(test, k1, k2)
            nd = sum(any(sl[max(0, int(np.ceil(e-30))):int(e)+1] >= 2) for e in ev)
            rows.append(dict(test=test, u_onset=k1, u_full=k2, events=len(ev), detected=nd, first_deformation_min=int(np.argmax(sl >= 2)) if (sl >= 2).any() else None))
    print(test, json.dumps(res[test], indent=1))
nd = sum(d['detected'] for t in res for d in res[t]['events']); ne = sum(len(res[t]['events']) for t in res)
lead = any((d['lead_min'] or 0) > 0 for t in res for d in res[t]['events'])
res['verdict'] = 'DETECTS' if nd >= ne/2 and lead else 'PARTIAL' if nd > 0 else 'BLIND'
res['detected_of_events'] = f'{nd}/{ne}'
print('VERDICT', res['verdict'], res['detected_of_events'])
sens = pd.DataFrame(rows); print(sens.to_string(index=False))
sens.to_csv(f'{OUT}/m5e_sensitivity_c2_grid.csv', index=False, lineterminator='\n')
json.dump(res, open(f'{OUT}/m5e_gate_result.json', 'w'), indent=1)
