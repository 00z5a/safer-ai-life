"""Second figure set (2026-12-16): framed panels on a warm ground, after the figures in Anthropic's recent posts.

1. redraws the twelve schematics of figs.py with the new palette and frame;
2. adds seven new ones for the front half of the article.
Output: figs/v2/<name>-<en|zh>.svg. The old figs/*.svg stay untouched.
"""
import html, os

HERE = os.path.dirname(os.path.abspath(__file__))
SEC = os.path.dirname(HERE) + '/article/'
OUT = SEC + 'figs/v2/'
os.makedirs(OUT, exist_ok=True)

V, C, G = '#5146c9', '#d3773f', '#0c7c60'          # checked with dataviz/validate_palette.js
VL, CL, GL = '#e1def4', '#f5dfd0', '#d8e6dc'       # light fills
INK, MUTED, LINE, SOFT = '#14222b', '#4c6272', '#a5c4d6', '#e4f2f8'
FRAME, PANEL = '#b2e6ee', '#f5fbfe'
FONT = "'Helvetica Neue',Helvetica,Arial,'PingFang SC','Noto Sans SC',sans-serif"


def save(name, lang, h, body, w=600):
    m, p = 12, 12                                  # frame width, inner padding
    o = m + p
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w + 2 * o} {h + 2 * o}" width="{w + 2 * o}" height="{h + 2 * o}" font-family="{FONT}">'
         f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>'
         f'<rect width="100%" height="100%" rx="4" fill="{FRAME}"/><rect x="{m}" y="{m}" width="{w + 2 * p}" height="{h + 2 * p}" rx="9" fill="{PANEL}"/>'
         f'<g transform="translate({o} {o})">{body}</g></svg>')
    open(f'{OUT}{name}-{lang}.svg', 'w', encoding='utf-8').write(s)


# ---- 1. the old schematics, same drawing code, new palette and frame ----
src = open(f'{HERE}/figs.py', encoding='utf-8').read()
a, b = src.index('def save('), src.index('def decay(')
src = src[:a] + src[b:]
for old, new in (('#257de0', V), ('#f47230', C), ('#00b894', G), ('#ec4647', '#b23a2e'), ('#191919', INK), ('#666666', MUTED), ('#d4d4d4', LINE),
                 ('#f4f6f8', SOFT), ('#eaf3fd', VL), ('#fdf1ea', CL), ('#ececec', '#dcedf5'), ('#c4c4c4', '#93b6ca')):
    assert old in src, old
    src = src.replace(old, new)
# the label plate in the middle of the first-30-days cycle has to match the panel
src = src.replace("box(230, 136, 140, 44, '#ffffff', '#ffffff')", f"box(230, 136, 140, 44, '{PANEL}', '{PANEL}')")
src = src.replace("agent='代理', deleg", "agent='agent', deleg").replace('攻击面：代理能碰到的一切', '攻击面：agent 能碰到的一切')
src = src.replace('ly, L[key], 13)', 'ly, L[key], 12)')      # legend of the decay chart was tight
exec(compile(src, 'figs.py (v2 palette)', 'exec'), {'__name__': 'figs', '__file__': f'{HERE}/figs.py', 'save': save})


# ---- 2. new figures ----
def t(x, y, s, size=15, anchor='start', color=INK, weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{html.escape(s)}</text>'


def ml(x, y, lines, size=15, anchor='start', color=INK, weight=400, lh=1.35):
    return ''.join(t(x, y + i * size * lh, s, size, anchor, color, weight) for i, s in enumerate(lines))


def box(x, y, w, h, fill=SOFT, stroke=LINE, rx=8, sw=1.2, dash=''):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def line(x1, y1, x2, y2, color=MUTED, w=1.5, dash='', end=False):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    e = ' marker-end="url(#a)"' if end else ''
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"{d}{e}/>'


def num(x, y, n, hollow=False, r=12):
    if hollow:
        return f'<circle cx="{x}" cy="{y}" r="{r - 1}" fill="{PANEL}" stroke="{INK}" stroke-width="1.6" stroke-dasharray="3 2.5"/>' + t(x, y + 5, str(n), 13, 'middle', INK, 700)
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{INK}"/>' + t(x, y + 5, str(n), 13, 'middle', '#ffffff', 700)


def moves(lang, L):
    """Six nested scales, each carrying the same four moves."""
    g, fills = '', ('#ecf6fa', '#e4f2f8', '#d4eaf4', VL, '#d3cff0', '#c3bdea')
    for i, s in enumerate(L['scales']):
        x, y = 4 + i * 11, 4 + i * 46
        w, h = 592 - i * 22, 300 - i * 46 - i * 5
        g += box(x, y, w, h, fills[i], INK if i == 5 else LINE, 9)
        g += t(x + 14, y + 29, s, 16, weight=700)
        g += ''.join(num(x + w - 112 + k * 29, y + 23, k + 1, k == 3, 11) for k in range(4))
    for k, s in enumerate(L['moves']):
        x, y = 16 + (k % 2) * 296, 334 + (k // 2) * 34
        g += num(x, y, k + 1, k == 3) + t(x + 20, y + 5, s, 15)
    save('moves', lang, 384, g)


def cantor(lang, L):
    g, segs = '', [(0.0, 1.0)]
    for n in range(6):
        y = 12 + n * 36
        g += t(0, y + 14, L['step'].format(n), 14, color=MUTED)
        g += ''.join(f'<rect x="{78 + a * 420:.2f}" y="{y}" width="{max((b - a) * 420, 1.2):.2f}" height="18" fill="{V}"/>' for a, b in segs)
        g += t(596, y + 14, f'{100 * (2 / 3) ** n:.0f}%', 15, 'end', weight=700)
        segs = [s for a, b in segs for s in ((a, a + (b - a) / 3), (b - (b - a) / 3, b))]
    g += t(596, 238, L['left'], 13, 'end', MUTED)
    save('cantor', lang, 244, g)


def guarantees(lang, L):
    g = num(12, 14, 1) + t(32, 20, L['in'], 17, weight=700) + t(0, 48, L['in2'], 14, color=MUTED)
    g += num(318, 14, 2) + t(338, 20, L['out'], 17, weight=700) + t(306, 48, L['out2'], 14, color=MUTED)
    g += line(288, 0, 288, 300, LINE, 1.2)
    for i, s in enumerate(L['no']):
        y = 66 + i * 78
        g += box(0, y, 268, 64, CL, C) + ml(16, y + (38 if len(s) == 1 else 27), s, 15)
        g += f'<path d="M240 {y + 26}l12 12m0 -12l-12 12" stroke="{C}" stroke-width="2.4" stroke-linecap="round"/>'
    for i, (a, s) in enumerate(L['yes']):
        y = 66 + i * 58.5
        g += box(306, y, 294, 48, GL, G) + t(320, y + 30, a, 15, weight=700) + t(L['dx'], y + 30, s, 14)
    save('guarantees', lang, 300, g)


def centres(lang, L):
    g = t(0, 16, L['one'], 17, weight=700) + t(312, 16, L['many'], 17, weight=700) + line(294, 0, 294, 320, LINE, 1.2)
    cx, cy = 138, 150
    for r, f in ((118, '#edf7fb'), (80, '#dcd9ee'), (42, '#b9b3e6')):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{f}" stroke="{LINE}"/>'
    g += t(cx, cy + 5, L['centre'], 15, 'middle', weight=700) + t(cx, cy - 55, L['margin'], 14, 'middle') + t(cx, cy - 93, L['edge'], 14, 'middle', MUTED)
    ax, ay = 220, 218
    g += f'<circle cx="{ax}" cy="{ay}" r="8" fill="{C}" stroke="{PANEL}" stroke-width="2"/>' + ml(150, 294, L['agent'], 13.5, 'middle') + f'<circle cx="{L["dotx"]}" cy="289" r="6" fill="{C}"/>'
    P = [(368, 86), (538, 86), (368, 216), (538, 216)]
    for i in range(4):
        for j in range(i + 1, 4):
            dead = 1 in (i, j)
            g += line(*P[i], *P[j], LINE if dead else V, 1.4 if dead else 2, '4 4' if dead else '')
    for i, (x, y) in enumerate(P):
        dead = i == 1
        dash = ' stroke-dasharray="5 4"' if dead else ''
        g += f'<circle cx="{x}" cy="{y}" r="36" fill="{PANEL if dead else VL}" stroke="{C if dead else V}" stroke-width="1.8"{dash}/>'
        g += t(x, y + 5, L['dead'] if dead else L['copy'], 14, 'middle', C if dead else INK, 700)
    g += ml(453, 294, L['note'], 13.5, 'middle')
    save('centres', lang, 320, g)


def unknowns(lang, L):
    g = box(190, 0, 220, 44, SOFT, LINE, 22) + t(300, 28, L['q'], 16, 'middle', weight=700)
    for x, k, fl, st in ((0, 'rel', VL, V), (312, 'abs', CL, C)):
        mid = x + 144
        g += line(300, 46, mid, 78, end=True)
        g += box(x, 80, 288, 84, fl, st) + t(mid, 108, L[k], 17, 'middle', weight=700) + ml(mid, 131, L[k + '1'], 14, 'middle', MUTED)
        g += line(mid, 166, mid, 192, end=True)
        g += box(x, 194, 288, 62, PANEL, LINE) + ml(mid, 220, L[k + '2'], 14.5, 'middle')
        g += line(mid, 258, mid, 284, end=True)
        g += box(x, 286, 288, 46, fl, st) + t(mid, 315, L[k + '3'], 16, 'middle', weight=700)
    save('unknowns', lang, 334, g)


def quadrant(lang, L):
    g = t(190, 16, L['rev'], 16, 'middle', weight=700) + t(454, 16, L['irr'], 16, 'middle', weight=700)
    for i, k in enumerate(('dat', 'und')):
        y = 30 + i * 172
        g += f'<text transform="translate(18 {y + 80}) rotate(-90)" font-size="16" font-weight="700" text-anchor="middle" fill="{INK}">{html.escape(L[k])}</text>'
        for j in range(2):
            x = 64 + j * 264
            head, what, eg = L['cells'][i][j]
            hot = (i, j) == (0, 1)
            g += box(x, y, 252, 160, CL if hot else '#ecf6fa', C if hot else LINE, 9, 2.2 if hot else 1.2)
            g += t(x + 16, y + 32, head, 18, weight=700) + ml(x + 16, y + 58, what, 15) + ml(x + 16, y + 118, eg, 14, color=MUTED)
    save('quadrant', lang, 362, g)


def judgment(lang, L):
    X0, k = 2, 4.9
    g, y = '', 14
    for title, rows in L['rows']:
        g += t(0, y, title, 15.5, weight=700)
        for lab, v, main in rows:
            g += f'<path d="M{X0} {y + 12}h{v * k - 4:.1f}a4 4 0 0 1 4 4v16a4 4 0 0 1 -4 4h-{v * k - 4:.1f}z" fill="{V if main else "#8fb2c6"}"/>'
            g += t(X0 + v * k + 9, y + 30, f'{v}%', 16, weight=700)
            g += t(X0 + v * k + 54, y + 30, lab, 14, color=MUTED) if v < 62 else t(X0 + 12, y + 30, lab, 14, color='#ffffff')
            y += 30
        y += 42 if y > 60 else 58
    x50 = X0 + 50 * k
    g += line(x50, 27, x50, 49, '#ffffff', 2) + line(x50, 51, x50, 59, INK, 1.6) + t(x50, 75, L['ref'], 13, 'middle', MUTED)
    save('judgment', lang, y - 18, g)


T = {
    'en': {
        moves: dict(scales=['An era or a region', 'A move between countries', 'A craft or a household', 'One person’s attention', 'A delegation chain', 'A single action'],
                    moves=['Name what can’t be known', 'Turn other unknowns into knowledge', 'Make failure recoverable', 'Leave the rest blank, and say so']),
        cantor: dict(step='Step {}', left='length that remains'),
        guarantees: dict(**{'in': 'Inside the model', 'in2': 'Guarantees we can’t get', 'out': 'Outside the model', 'out2': 'Limits we can set'},
                         no=[['Proof of how it will', 'behave everywhere'], ['Assurance that it', 'is aligned'], ['A certificate that no input', 'causes a given harm']],
                         yes=[('Isolate', 'what it can touch'), ('Reverse', 'what it has done'), ('Duplicate', 'what matters'), ('Record', 'what happened')], dx=406),
        centres: dict(one='One strong centre', many='Several independent ones', centre='Centre', margin='Near margin', edge='Frontier', dotx=38, agent=['An agent with real credentials', 'and unaudited plugins'],
                      copy='Copy', dead='Failed', note=['One fails, and the others', 'still hold what you need']),
        unknowns: dict(q='Something I don’t know', rel='Relative unknown', rel1=['Someone, or some document,', 'already knows'], rel2=['Records, AI retrieval,', 'asking people'], rel3='Becomes known',
                       **{'abs': 'Absolute unknown', 'abs1': ['Nobody knows yet', ''], 'abs2': ['Reversible actions,', 'buffers'], 'abs3': 'Gets your attention'}),
        quadrant: dict(rev='Can be undone', irr='Can’t be undone', dat='Recorded', und='Not recorded',
                       cells=[[('Roll back', ['Let the agent act,', 'and revert if it fails.'], ['Version control, undo,', 'snapshots']),
                               ('Review first', ['The agent drafts and a', 'person approves.'], ['Transfers, filings, messages', 'to institutions'])],
                              [('Advise only', ['The AI suggests. The person', 'does it, and redoes it.'], ['Cooking, choosing clothes', '']),
                               ('Keep a buffer', ['Spares, slack and offline', 'copies absorb the loss.'], ['A lost key, a missed', 'connection'])]]),
        judgment: dict(ref='50% = no influence', rows=[('Choices that matched the agent’s lean', [('four analytical decisions', 86, True)]),
                                                        ('Dropped a preference they had already stated (38 cases)', [('when the agent disagreed', 60, True), ('when the agent agreed', 6, False)]),
                                                        ('Explaining the choices afterwards', [('repeated the agent’s argument at least once', 77, True), ('credited the agent', 15, False)])]),
    },
    'zh': {
        moves: dict(scales=['时代或地区', '跨国搬迁', '手艺或家庭', '一个人的注意力', '一条委托链', '一个动作'],
                    moves=['点名无法知道的东西', '把其余未知变成已知', '让失败可恢复', '剩下的留白，并且说明']),
        cantor: dict(step='第 {} 步', left='剩余长度'),
        guarantees: dict(**{'in': '模型内部', 'in2': '拿不到的保证', 'out': '模型外部', 'out2': '可以设的限制'},
                         no=[['证明它在任何情况下', '会怎么做'], ['保证它已经对齐']
                             , ['证明没有输入会造成', '某种伤害']],
                         yes=[('隔离', '它能碰到的东西'), ('撤销', '它做过的动作'), ('备份', '要紧的东西'), ('记录', '发生过什么')], dx=372),
        centres: dict(one='一个强中心', many='几个独立的中心', centre='中心', margin='近边缘', edge='边墙', dotx=82, agent=['拿着真实凭证、', '装着未审计插件的 agent'],
                      copy='副本', dead='失效', note=['一个失效，其余几个', '还留着你需要的东西']),
        unknowns: dict(q='我不知道的事', rel='相对未知', rel1=['别人或某份文档', '已经知道'], rel2=['记录、AI 检索、', '问人'], rel3='变成已知',
                       **{'abs': '绝对未知', 'abs1': ['目前没有人知道', ''], 'abs2': ['可撤销的动作、', '缓冲'], 'abs3': '留给你的注意力'}),
        quadrant: dict(rev='能撤销', irr='不能撤销', dat='有记录', und='无记录',
                       cells=[[('回滚', ['让 agent 去做，', '出错就退回。'], ['版本控制、撤销、快照', '']),
                               ('先审后做', ['agent 起草，', '人来批准。'], ['转账、申报、', '发给机构的邮件'])],
                              [('只给建议', ['AI 提建议，', '人动手，也由人重做。'], ['做饭、选衣服', '']),
                               ('留缓冲', ['用备品、余量和离线副本', '吸收损失。'], ['丢钥匙、误车', ''])]]),
        judgment: dict(ref='50% = 没有影响', rows=[('与 agent 倾向一致的选择', [('四项分析决定合计', 86, True)]),
                                                ('放弃自己已经说出的偏好（38 例）', [('agent 不同意时', 60, True), ('agent 同意时', 6, False)]),
                                                ('事后解释自己的选择', [('至少一次复述了 agent 的论点', 77, True), ('说明了论点来自 agent', 15, False)])]),
    },
}
for lang, d in T.items():
    for fn, L in d.items():
        fn(lang, L)
print(len(os.listdir(OUT)), 'files in', OUT)
