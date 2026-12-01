"""Tiny transient circuit simulator: MNA, Newton-Raphson, adaptive backward Euler.
Fixed-voltage nodes (rails/sources) are given as functions of time."""
import numpy as np

VT = 0.025852

def lexp(x):
    """exp with linear continuation above 40 to avoid overflow; returns (f, df/dx)."""
    if x < 40.0:
        e = np.exp(x); return e, e
    e = np.exp(40.0); return e * (1 + x - 40.0), e


class Circuit:
    def __init__(self):
        self.idx = {}; self.names = []; self.fixed = {}; self.el = []

    def n(self, name):
        if name not in self.idx:
            self.idx[name] = len(self.names); self.names.append(name)
        return self.idx[name]

    def fix(self, name, f):
        self.fixed[self.n(name)] = f if callable(f) else (lambda t, v=f: v)

    # ---- elements -------------------------------------------------
    def R(self, a, b, r): self.el.append(('R', self.n(a), self.n(b), 1.0 / r))
    def C(self, a, b, c): self.el.append(('C', self.n(a), self.n(b), c))
    def D(self, a, k, Is=2e-9, N=1.8): self.el.append(('D', self.n(a), self.n(k), Is, N))
    def Q(self, c, b, e, pnp=False, Is=1e-14, bf=200, br=3, cbe=4e-12, cbc=2e-12):
        self.el.append(('Q', self.n(c), self.n(b), self.n(e), -1 if pnp else 1, Is, bf, br))
        self.C(b, e, cbe); self.C(b, c, cbc)
    def J(self, d, g, s, vp=-0.8, idss=0.5e-3, lam=0.01):
        self.el.append(('J', self.n(d), self.n(g), self.n(s), vp, idss / vp ** 2, lam))
        self.D(g, s, Is=1e-14, N=1.0); self.D(g, d, Is=1e-14, N=1.0)
        self.C(g, s, 3e-12); self.C(g, d, 3e-12)
    def OA(self, p, m, o, A=2e4, vsat=13.0, rout=75.0):
        self.el.append(('OA', self.n(p), self.n(m), self.n(o), A, vsat, 1.0 / rout))

    # ---- assembly -------------------------------------------------
    def stamp(self, v, v0, dt):
        N = len(self.names); F = np.zeros(N); Jm = np.zeros((N, N))
        def g(a, b, cond):
            Jm[a, a] += cond; Jm[b, b] += cond; Jm[a, b] -= cond; Jm[b, a] -= cond
        for e in self.el:
            k = e[0]
            if k == 'R':
                _, a, b, G = e; i = G * (v[a] - v[b]); F[a] += i; F[b] -= i; g(a, b, G)
            elif k == 'C':
                _, a, b, c = e
                if dt is None: continue
                G = c / dt; i = G * ((v[a] - v[b]) - (v0[a] - v0[b])); F[a] += i; F[b] -= i; g(a, b, G)
            elif k == 'D':
                _, a, kk, Is, Nn = e; vd = v[a] - v[kk]
                ex, dex = lexp(vd / (Nn * VT)); i = Is * (ex - 1) + 1e-12 * vd
                G = Is * dex / (Nn * VT) + 1e-12
                F[a] += i; F[kk] -= i; g(a, kk, G)
            elif k == 'Q':
                _, c, b, em, p, Is, bf, br = e
                vbe = p * (v[b] - v[em]); vbc = p * (v[b] - v[c])
                fe, dfe = lexp(vbe / VT); fc, dfc = lexp(vbc / VT)
                ic = Is * (fe - fc) - Is / br * (fc - 1)
                ib = Is / bf * (fe - 1) + Is / br * (fc - 1)
                # derivatives wrt vbe, vbc (pre-polarity); polarity cancels in Jacobian
                dic_dbe = Is * dfe / VT; dic_dbc = -Is * dfc / VT - Is / br * dfc / VT
                dib_dbe = Is / bf * dfe / VT; dib_dbc = Is / br * dfc / VT
                ic *= p; ib *= p; ie = -(ic + ib)
                gmin = 1e-12
                F[c] += ic; F[b] += ib; F[em] += ie
                # vbe = vb - ve, vbc = vb - vc
                for node, dbe, dbc in ((c, dic_dbe, dic_dbc), (b, dib_dbe, dib_dbc)):
                    Jm[node, b] += dbe + dbc; Jm[node, em] -= dbe; Jm[node, c] -= dbc
                dbe = -(dic_dbe + dib_dbe); dbc = -(dic_dbc + dib_dbc)
                Jm[em, b] += dbe + dbc; Jm[em, em] -= dbe; Jm[em, c] -= dbc
                g(b, em, gmin); g(b, c, gmin)
            elif k == 'J':
                _, d, gg, s, vp, beta, lam = e
                sw = v[d] < v[s]
                dd, ss = (s, d) if sw else (d, s)
                vgs = v[gg] - v[ss]; vds = v[dd] - v[ss]
                # smooth overdrive
                x = (vgs - vp) / 0.02
                if x > 30: vov, dvov = vgs - vp, 1.0
                else:
                    vov = 0.02 * np.log1p(np.exp(x)); dvov = 1 / (1 + np.exp(-x))
                if vds >= vov:
                    i0 = beta * vov ** 2; di_dvov = 2 * beta * vov; di_dvds0 = 0.0
                else:
                    i0 = beta * (2 * vov * vds - vds ** 2); di_dvov = 2 * beta * vds; di_dvds0 = beta * (2 * vov - 2 * vds)
                m = 1 + lam * vds; i = i0 * m
                dgs = di_dvov * dvov * m; dds = di_dvds0 * m + i0 * lam
                F[dd] += i; F[ss] -= i
                # i depends on vgs = vg - vs, vds = vd - vs
                for node, sgn in ((dd, 1), (ss, -1)):
                    Jm[node, gg] += sgn * dgs; Jm[node, dd] += sgn * dds; Jm[node, ss] -= sgn * (dgs + dds)
                g(dd, ss, 1e-12)
            elif k == 'OA':
                _, pp, mm, o, A, vs, G = e
                u = A * (v[pp] - v[mm]) / vs; th = np.tanh(u); vt = vs * th
                dvt = A * (1 - th * th)
                i = G * (v[o] - vt); F[o] += i
                Jm[o, o] += G; Jm[o, pp] -= G * dvt; Jm[o, mm] += G * dvt
        return F, Jm

    def solve(self, v, v0, dt, t, maxit=80):
        unk = np.array([i for i in range(len(self.names)) if i not in self.fixed])
        for i, f in self.fixed.items(): v[i] = f(t)
        for it in range(maxit):
            F, Jm = self.stamp(v, v0, dt)
            Fu = F[unk]; Ju = Jm[np.ix_(unk, unk)]
            try: dv = -np.linalg.solve(Ju, Fu)
            except np.linalg.LinAlgError: return False, v, it
            mx = np.max(np.abs(dv))
            if mx > 0.4: dv *= 0.4 / mx
            v[unk] += dv
            if mx < 1e-7: return True, v, it
        return False, v, maxit

    def tran(self, tstop, dtmax=20e-6, dtmin=1e-10, record=(), dvmax=0.25):
        N = len(self.names); v = np.zeros(N); t = 0.0; dt = 1e-7
        T = [0.0]; W = {r: [0.0] for r in record}
        while t < tstop:
            dt = min(dt, dtmax, tstop - t)
            ok, vn, it = self.solve(v.copy(), v, dt, t + dt)
            step = np.max(np.abs(vn - v)) if ok else np.inf
            if (not ok or step > dvmax) and dt > dtmin:
                dt *= 0.3; continue
            t += dt; v = vn
            T.append(t)
            for r in record: W[r].append(v[self.idx[r]])
            if step < dvmax * 0.3 and it < 8: dt *= 1.6
        return np.array(T), {k: np.array(x) for k, x in W.items()}
