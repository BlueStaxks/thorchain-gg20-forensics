# Draws Figures 1-7 of the report from the JSON written by fig_data.py.
# Usage: python figs.py <data_dir> <out_dir> [png|pdf]   -> <out_dir>/fig*.png at 200 dpi (default), or vector fig*.pdf
import json, sys, os, statistics as st
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
D, O = sys.argv[1], sys.argv[2]
EXT = sys.argv[3] if len(sys.argv) > 3 else 'png'
os.makedirs(O, exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'axes.unicode_minus': False, 'mathtext.fontset': 'dejavusans',
                     'pdf.fonttype': 42, 'ps.fonttype': 42})
K, G1, G2, G3 = '#111111', '#555555', '#8a8a8a', '#b5b5b5'
J = lambda n: json.load(open(os.path.join(D, n)))

def save(fig, name):
    path = os.path.join(O, name + '.' + EXT)
    if EXT == 'pdf': fig.savefig(path, metadata={'CreationDate': None})   # no timestamp, so reruns are byte-identical
    else: fig.savefig(path, dpi=200)
    plt.close(fig)

def finish(fig, ax, title, note=None, left=0.09, right=0.74, top=0.88, bottom=0.14):
    ax.set_title(title, fontsize=13, fontweight='bold', loc='left', pad=14)
    ax.grid(axis='y', color='#dddddd', lw=0.8); ax.set_axisbelow(True)
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    if note: fig.text(0.01, 0.01, note, fontsize=9, color=G1)
    plt.subplots_adjust(left=left, right=right, top=top, bottom=bottom)

# ---------- Figure 1: attack overview ----------
def fig_overview():
    fig = plt.figure(figsize=(9.6, 3.9), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 96); ax.set_ylim(0, 39); ax.axis('off')
    def box(x, y, w, h, lw=1.4, ls='-', fc='white', ec=K):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=1.0', lw=lw, ls=ls, fc=fc, ec=ec))
    def arrow(x0, y0, x1, y1, cs='arc3', c=K):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=13, lw=1.3, color=c, connectionstyle=cs, shrinkA=0, shrinkB=0))
    def lines(x, y, rows):
        for txt, size, color, weight in rows:
            ax.text(x, y, txt, ha='center', va='center', fontsize=size, color=color, fontweight=weight); y -= 2.75 if size < 9.6 else 3.1
    HB, TB, RF = 9.8, 9.3, 8.4          # header, body and section-reference font sizes
    ax.text(1.0, 36.6, "Each failed signing session gives A one residue of every peer's share", fontsize=13, fontweight='bold', va='center')
    # key generation
    box(0.6, 8.6, 16.2, 21)
    lines(8.7, 27.0, [('Key generation', HB, K, 'bold'), ('(once)', TB, K, 'normal'), ('malicious key', TB, K, 'normal'),
                      (r'$N=\ell_1\cdots\ell_{17}\cdot P$', TB, K, 'normal'), ('passes all checks', TB, K, 'normal'), ('Sec. 3.3', RF, G2, 'normal')])
    # per-session loop
    box(18.8, 3.0, 58.6, 29.6, lw=1.1, ls=(0, (4, 3)), fc='#f6f6f6', ec=G1)
    ax.text(48.1, 30.3, 'Every signing session (none completes; each one ends in a failure)', ha='center', va='center', fontsize=9.6, color=G1)
    steps = [('1. A → B', [r'$c_A=E_A(a)$', r'$a=N/\ell$', 'passes range proof'], 'Secs. 3.4.1, 3.5'),
             ('2. B → A', [r'returns $c_B$', r'$b=w_B^S$', '(depends on set S)'], 'Sec. 3.2.2'),
             ('3. A decrypts', ['removes the mask', r'$b\ \mathrm{mod}\ \ell$', '(about 16 bits)'], 'Secs. 3.4.1–3.4.2'),
             ('4. A aborts', ['round 3,', 'keysign fails,', 'tx is re-signed'], 'Sec. 3.4.3')]
    w = 13.3; xs = [20.0 + i * (w + 1.15) for i in range(4)]
    for x, (head, body, ref) in zip(xs, steps):
        box(x, 8.6, w, 18.6, fc='white')
        lines(x + w/2, 24.6, [(head, HB, K, 'bold')] + [(t, TB, K, 'normal') for t in body] + [(ref, RF, G2, 'normal')])
    for a, b in zip(xs[:-1], xs[1:]): arrow(a + w + 0.1, 17.9, b - 0.1, 17.9)
    arrow(xs[3] + w/2, 8.4, xs[0] + w/2, 8.4, cs='arc3,rad=-0.12', c=G1)
    ax.text(48.1, 4.5, 'Every retry opens a new MtA run, so residues pile up one at a time', ha='center', va='center', fontsize=9.3, color=G1)
    # combination
    box(79.2, 8.6, 16.2, 21)
    lines(87.3, 27.0, [('Combining', HB, K, 'bold'), ('(Sec. 4)', TB, K, 'normal'), ('CRT: 16× one set', TB, K, 'normal'),
                        ('lattice: 17× per peer', TB, K, 'normal'), (r'$x_j$ of 11 honest', TB, K, 'normal'), (r'→ private key $x$', TB, K, 'normal')])
    arrow(17.0, 19.1, 18.6, 19.1); arrow(77.6, 19.1, 79.0, 19.1)
    save(fig, 'fig1_overview')

# ---------- Figure 2: message flow of the Paillier-based MtA ----------
def fig_mta():
    fig = plt.figure(figsize=(9.6, 5.1), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 96); ax.set_ylim(0, 51); ax.axis('off')
    def box(x, y, w, h, lw=1.4, fc='white'):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=1.0', lw=lw, fc=fc, ec=K))
    def arrow(x0, y0, x1, y1):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=14, lw=1.4, color=K, shrinkA=0, shrinkB=0))
    xa, xb = 21, 75
    ax.text(1.0, 48.4, r'The two shares $Y$ and $-r_0$ sum to the product $ab$', fontsize=13, fontweight='bold', va='center')
    box(6, 36.5, 30, 7.5); box(60, 36.5, 30, 7.5)
    ax.text(xa, 41.9, 'A', ha='center', va='center', fontsize=12, fontweight='bold')
    ax.text(xa, 38.6, r'Paillier key $N$, input $a$', ha='center', va='center', fontsize=10.5, color='#333333')
    ax.text(xb, 41.9, 'B', ha='center', va='center', fontsize=12, fontweight='bold')
    ax.text(xb, 38.6, r'input $b$, mask $r_0$', ha='center', va='center', fontsize=10.5, color='#333333')
    for x in (xa, xb): ax.plot([x, x], [36.3, 12.6], color=G2, lw=1.1, ls=(0, (3, 3)))
    arrow(xa, 28.0, xb, 28.0)
    ax.text(48, 32.0, r'$c_A=E_A(a,\omega_1)$', ha='center', va='center', fontsize=11.5)
    ax.text(48, 29.6, r'+ range proof for $a$', ha='center', va='center', fontsize=10, color='#333333')
    ax.text(48, 25.6, 'Step 1 · A sends its encrypted input', ha='center', va='center', fontsize=10, color=G1)
    arrow(xb, 17.0, xa, 17.0)
    ax.text(48, 21.4, r'$c_B=c_A^{\,b}\cdot E_A(r_0,\omega_2)$', ha='center', va='center', fontsize=11.5)
    ax.text(48, 18.8, r'+ proof that $c_B$ was computed correctly', ha='center', va='center', fontsize=10, color='#333333')
    ax.text(48, 14.6, 'Step 2 · B computes homomorphically and replies', ha='center', va='center', fontsize=10, color=G1)
    box(6, 4.5, 30, 7.8); box(60, 4.5, 30, 7.8); box(38.5, 5.6, 19, 5.6, lw=2.0, fc='#ececec')
    ax.text(xa, 10.0, 'A decrypts', ha='center', va='center', fontsize=10.5, color='#333333')
    ax.text(xa, 6.9, r'$Y=D_A(c_B)=ab+r_0$', ha='center', va='center', fontsize=11.5)
    ax.text(xb, 10.0, 'B keeps as its share', ha='center', va='center', fontsize=10.5, color='#333333')
    ax.text(xb, 6.9, r'$-r_0$', ha='center', va='center', fontsize=11.5)
    ax.text(48, 8.4, r'$\mathbf{Y+(-r_0)=ab}$', ha='center', va='center', fontsize=12.5)
    arrow(36.2, 8.4, 38.3, 8.4); arrow(59.8, 8.4, 57.7, 8.4)
    ax.text(48, 1.8, 'Step 3 · once A decrypts, the two shares add up to the product', ha='center', va='center', fontsize=10, color=G1)
    save(fig, 'fig2_mta')

# ---------- Figure 3: LLL success rate vs number of samples ----------
def fig_lll():
    r = J('lll.json')
    fig, ax = plt.subplots(figsize=(9.6, 5.0), dpi=200)
    S = [('three', 'Product of three primes (about 48 bits)', G3, '-', 'D', 256/48),
         ('two', 'Product of two primes (about 32 bits)', G2, '-', '^', 256/32),
         ('fixed65537', 'One prime, fixed at 65537 (about 16 bits)', G2, '--', 's', None),
         ('primes17', 'One prime, random among 17 (about 16 bits)', K, '-', 'o', 256/16)]
    for key, lab, c, ls, mk, thr in S:
        pts = sorted((int(d), v) for d, v in r[key].items())
        ax.plot([p[0] for p in pts], [p[1] for p in pts], ls=ls, color=c, lw=2, marker=mk, ms=6, label=lab, zorder=3)
    for thr, txt in ((256/48, '256/48'), (256/32, '256/32'), (256/16, '256/16')):
        ax.axvline(thr, color=G3, ls=':', lw=1.1, zorder=1)
        ax.text(thr, 104, txt, ha='center', va='bottom', fontsize=9.5, color=G1)
    ax.set_xlim(2.5, 20.5); ax.set_ylim(-4, 112); ax.set_xticks(range(3, 21))
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel('Number of samples d in the lattice', fontsize=11)
    ax.set_ylabel(r'$x_B$ recovered (out of 100 trials)', fontsize=11)
    ax.text(4.9, 52, 'Three primes\n(about 48 bits)', ha='right', va='center', fontsize=10.5, color=G2)
    ax.text(8.75, 52, 'Two primes\n(about 32 bits)', ha='left', va='center', fontsize=10.5, color=G2)
    ax.text(15.55, 60, 'One prime (about 16 bits)\nsolid: random among 17\ndashed: fixed at 65537', ha='right', va='center', fontsize=10.5, color=K, linespacing=1.5)
    finish(fig, ax, r'LLL recovers the key as soon as the samples carry more than 256 bits ($\log_2 q$)',
           note='Dotted lines: 256 divided by the bits per sample. The signing set (12 of 18) is drawn afresh for every sample.', right=0.97, top=0.86)
    save(fig, 'fig3_lll')

# ---------- Figure 4: signing-set frequencies ----------
def fig_sets():
    r = J('sets.json'); T = 400000
    fig, ax = plt.subplots(figsize=(9.6, 5.0), dpi=200)
    sty = {'0': (K, '-'), '2': (G2, '-'), '4': (G2, '--'), '6': (K, '--')}
    for k in ('0', '2', '4', '6'):
        f = [x for x in r[k]['top'] if x * T >= 20]
        c, ls = sty[k]
        lab = f"κ = {k}: most frequent set {r[k]['pmax']*100:.{1 if r[k]['pmax'] < 0.1 else 0}f}%"
        ax.plot(range(1, len(f) + 1), f, color=c, ls=ls, lw=2, drawstyle='steps-post' if k == '0' else 'default', label=lab)
    ax.legend(loc='upper right', frameon=False, fontsize=10, handlelength=2.6)
    u = 1 / 12376
    ax.plot([1, 12376], [u, u], color=G3, lw=2)
    ax.text(14000, u, 'Random order: each of\nthe 12,376 sets 0.008%', ha='left', va='center', fontsize=10, color=G2)
    ax.axhline(0.018, color=G1, ls=(0, (4, 3)), lw=1)
    ax.text(14000, 0.018, 'Probability of the most\nfrequent set implied\nby 864 ≈ 1.8%', ha='left', va='center', fontsize=10, color=G1)
    ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(0.8, 13000); ax.set_ylim(4e-5, 1.2)
    ax.set_yticks([1e-4, 1e-3, 1e-2, 1e-1, 1]); ax.set_yticklabels(['0.01%', '0.1%', '1%', '10%', '100%'])
    ax.set_xticks([1, 10, 100, 1000, 10000]); ax.set_xticklabels(['1', '10', '100', '1,000', '10,000'])
    ax.set_xlabel('Frequency rank of the signing set (log scale)', fontsize=11)
    ax.set_ylabel('Probability that a session uses the set (log scale)', fontsize=11)
    finish(fig, ax, 'The closer the response order is to fixed, the more often one signing set recurs',
           note='400,000 sessions per κ (n = 18, uniform leader, A answers first). Sets seen fewer than 20 times are omitted.', left=0.11, right=0.76)
    save(fig, 'fig4_sets')

# ---------- Figure 5: failures needed vs kappa ----------
def fig_kappa():
    res = J('sec4.json')
    S = {'crt': ('CRT, leader turns unused', K, '-', 'o'), 'crt-leader': ('CRT, same set\nwhen leader', G2, '-', 'o'), 'lattice': ('Lattice, any sets', G2, '--', 's')}
    fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=200)
    ks = [0, 1, 2, 3, 4, 5, 6, 8]
    for m in ('lattice', 'crt-leader', 'crt'):
        Ms = [res[f'{m}|{k}'] for k in ks]
        ys = [st.mean(x) for x in Ms]; lab, c, ls, mk = S[m]
        ax.vlines(ks, [x[30] for x in Ms], [x[270] for x in Ms], colors=c, alpha=0.45, lw=2)
        ax.plot(ks, ys, ls=ls, color=c, lw=2, marker=mk, ms=5)
        ax.text(8.15, ys[-1], lab, va='center', fontsize=10.5, color=c)
    ax.axhline(864, color=G1, ls=(0, (4, 3)), lw=1)
    ax.text(0.1, 864 * 1.08, 'Reported failures: 864', ha='left', va='bottom', fontsize=10.5, color='#333333')
    m6 = st.mean(res['crt|6'])
    ax.annotate(f'{round(m6)}', (6, m6), xytext=(-12, 10), textcoords='offset points', ha='right', fontsize=11, fontweight='bold', color=K)
    ax.set_yscale('log'); ax.set_ylim(10, 3000); ax.set_xlim(-0.2, 8.2)
    ax.set_yticks([10, 30, 100, 300, 1000, 3000]); ax.set_yticklabels(['10', '30', '100', '300', '1,000', '3,000'])
    ax.set_xticks(ks)
    ax.set_xlabel('Response-order jitter κ (in ranks)', fontsize=11)
    ax.set_ylabel('Signing failures until key recovery (mean, log scale)', fontsize=11)
    finish(fig, ax, 'Only the CRT attacker that ignores its leader turns needs about 864 failures', note='Vertical bars: 10th–90th percentile of 300 trials.')
    save(fig, 'fig5_kappa')

# ---------- Figure 6: one session sequence, CRT vs lattice ----------
def fig_traj():
    r = J('traj.json')
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 4.6), dpi=200, gridspec_kw=dict(width_ratios=[1.45, 1]))
    M = r['M_crt']; x = list(range(1, M + 1))
    for i, c in reversed(list(enumerate(r['curves']))):
        a1.step(x, c, where='post', color=K if i == 0 else G3, lw=2.2 if i == 0 else 1.3)
    a1.axhline(16, color=G1, ls=(0, (4, 3)), lw=1)
    a1.text(12, 15.5, '16 needed for CRT', fontsize=10, color=G1, va='top')
    a1.annotate(f'Failure {M}: one set reaches 16', (M, 16), xytext=(M * 0.48, 17.3), ha='left', va='center', fontsize=10, color=K,
                arrowprops=dict(arrowstyle='-', color=K, lw=0.8, shrinkB=2))
    a1.text(12, 12.6, f"Distinct sets seen: {r['distinct']}\nSeen only once: {r['once']} ({r['once']/r['distinct']*100:.0f}%)\n"
                     f"Second most frequent set: {r['top_counts'][1]} times", fontsize=10, color=G1, va='top', linespacing=1.5)
    a1.set_xlim(0, M * 1.02); a1.set_ylim(0, 18.5); a1.set_yticks([0, 4, 8, 12, 16])
    a1.set_xlabel('Signing failures (sessions)', fontsize=11); a1.set_ylabel('Times the set has appeared', fontsize=11)
    a1.set_title('(a) CRT: running counts of the six most frequent sets', fontsize=11, loc='left', pad=8)
    L = r['M_lat']; X = 45
    for c in r['per']:
        a2.plot(range(1, X + 1), c[:X], color=G3, lw=1.1)
    a2.axhline(17, color=G1, ls=(0, (4, 3)), lw=1)
    a2.text(1.5, 17.6, '17 needed for the lattice', fontsize=10, color=G1, va='bottom')
    a2.axvline(L, color=K, lw=1.6)
    a2.text(L + 0.8, 0.6, f'Failure {L}:\n11 reach 17', fontsize=10, color=K, va='bottom')
    a2.set_xlim(0, X); a2.set_ylim(0, 32)
    a2.set_xlabel('Signing failures (sessions)', fontsize=11); a2.set_ylabel('Sessions joined, per validator', fontsize=11)
    a2.set_title('(b) Lattice: the 17 honest validators', fontsize=11, loc='left', pad=8)
    for a in (a1, a2):
        a.grid(axis='y', color='#dddddd', lw=0.8); a.set_axisbelow(True)
        for s in ('top', 'right'): a.spines[s].set_visible(False)
    fig.suptitle(f'Same sessions, κ = 6: the lattice attacker recovers the key after {L} failures, CRT after {M}', x=0.01, ha='left', fontsize=12.5, fontweight='bold')
    plt.subplots_adjust(left=0.07, right=0.98, top=0.82, bottom=0.13, wspace=0.22)
    save(fig, 'fig6_traj')

# ---------- Figure 7: lattice variants vs kappa ----------
def fig_variants():
    r = J('fail.json'); s4 = J('sec4.json')
    fig, ax = plt.subplots(figsize=(9.6, 5.4), dpi=200)
    ks = ['0', '1', '2', '3', '4', '5', '6', '8', 'rnd']; xs = [0, 1, 2, 3, 4, 5, 6, 8, 9.6]
    crt = [st.mean(s4[f'crt|{k}']) for k in ks[:-1]]
    ax.plot(xs[:-1], crt, color=G3, lw=1.6, ls='-', marker='o', ms=4, zorder=2)
    ax.text(8.15, crt[-1], '(reference) CRT,\nleader turns unused', va='center', fontsize=10, color=G2)
    S = [('seventeen', 'Lattice, 17 primes (17 samples)', K, '-', 'o'), ('one', 'Lattice, one prime 65537 (17 samples)', G1, '--', 's'),
         ('two', 'Lattice, product of two primes (9 samples)', G2, '-', '^'), ('three', 'Lattice, product of three primes (6 samples)', G2, ':', 'D')]
    ypos = {}
    for key, lab, c, ls, mk in S:
        px, py, lo, hi = [], [], [], []
        for x, k in zip(xs, ks):
            v = r[f'{key}|{k}']
            if v is None: continue
            px.append(x); py.append(st.mean(v)); lo.append(v[len(v)//10]); hi.append(v[len(v)*9//10])
        ax.vlines(px, lo, hi, colors=c, alpha=0.4, lw=2)
        ax.plot([p for p in px if p < 9], py[:len([p for p in px if p < 9])], ls=ls, color=c, lw=2, marker=mk, ms=5, zorder=3)
        ax.plot(px[-1], py[-1], marker=mk, ms=6, color=c, ls='none', zorder=3)
        ypos[key] = (py, c, lab)
    ax.plot([0], [4000], marker='^', color=G1, ms=8, clip_on=False)
    ax.text(0.2, 4000, 'One prime, κ = 0: only 7 distinct sets, no recovery', fontsize=10, color=G1, va='center')
    ax.annotate(f"{round(ypos['one'][0][0]):,}", (1, ypos['one'][0][0]), xytext=(9, -12), textcoords='offset points', va='center', fontsize=10.5, color=G1)
    for key, dy in (('seventeen', 1.0), ('one', 1.0), ('two', 1.0), ('three', 1.0)):
        pass
    ax.axhline(864, color=G1, ls=(0, (4, 3)), lw=1)
    ax.text(2.2, 864 * 1.08, 'Reported failures: 864', ha='left', va='bottom', fontsize=10.5, color='#333333')
    ax.set_yscale('log'); ax.set_ylim(5, 5000); ax.set_xlim(-0.3, 10.1)
    ax.set_yticks([5, 10, 30, 100, 300, 1000, 3000]); ax.set_yticklabels(['5', '10', '30', '100', '300', '1,000', '3,000'])
    ax.set_xticks(xs); ax.set_xticklabels(['0', '1', '2', '3', '4', '5', '6', '8', 'random'])
    ax.axvline(8.8, color='#dddddd', lw=0.8)
    ax.set_xlabel('Response-order jitter κ (in ranks)', fontsize=11)
    ax.set_ylabel('Signing failures until key recovery (mean, log scale)', fontsize=11)
    h = [plt.Line2D([], [], color=c, ls=ls, marker=mk, lw=2, ms=5) for _, _, c, ls, mk in S]
    ax.legend(h, [s[1] for s in S], loc='center right', bbox_to_anchor=(1.0, 0.43), frameon=False, fontsize=10.5, handlelength=2.6)
    finish(fig, ax, 'Lattice attackers need one to two orders of magnitude fewer than 864 failures\n(one prime is the exception at κ ≤ 1)',
           note='Vertical bars: 10th–90th percentile of 300 trials. With few primes, each (set, prime) pair counts as a sample only once.', right=0.97)
    save(fig, 'fig7_variants')

for f in (fig_overview, fig_mta, fig_lll, fig_sets, fig_kappa, fig_traj, fig_variants): f()
print('ok')
