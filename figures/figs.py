"""Draw the article's figures (en + zh) and write them into article/figs/."""
import html, os

SEC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/article/'
FIG = SEC + 'figs/'
B, O, A, R = '#257de0', '#f47230', '#00b894', '#ec4647'
INK, MUTED, LINE, SOFT = '#191919', '#666666', '#d4d4d4', '#f4f6f8'
os.makedirs(FIG, exist_ok=True)


def t(x, y, s, size=14, anchor='start', color=INK, weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}">{html.escape(s)}</text>'


def box(x, y, w, h, fill=SOFT, stroke=LINE, rx=8, sw=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def line(x1, y1, x2, y2, color=MUTED, w=1.5, dash='', start=False, end=False):
    a = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{w}"'
    a += f' stroke-dasharray="{dash}"' if dash else ''
    a += ' marker-start="url(#a)"' if start else ''
    a += ' marker-end="url(#a)"' if end else ''
    return a + '/>'


def save(name, lang, h, body, w=600):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
         f'font-family="system-ui,-apple-system,\'PingFang SC\',sans-serif"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" '
         f'markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{MUTED}"/></marker></defs>'
         f'<rect width="100%" height="100%" fill="#ffffff"/>{body}</svg>')
    open(f'{FIG}{name}-{lang}.svg', 'w', encoding='utf-8').write(s)


def decay(lang, L):
    x0, x1, y0, y1, n, floor = 58, 530, 52, 300, 12, .15
    X = lambda k: x0 + (x1 - x0) * k / n
    Y = lambda v: y1 - (y1 - y0) * v
    g = ''.join(line(x0, Y(v), x1, Y(v), '#ececec', 1) + t(x0 - 8, Y(v) + 4, f'{v:g}', 12, 'end', MUTED) for v in (0, .25, .5, .75, 1))
    g += ''.join(t(X(k), y1 + 18, str(k), 12, 'middle', MUTED) for k in range(0, n + 1, 2))
    g += line(x0, Y(floor), x1, Y(floor), MUTED, 1.5, '5 4') + t(x1, Y(floor) + 17, L['floor'], 12, 'end', MUTED)
    series = [('pow', B, lambda k: .8 ** k), ('log', O, lambda k: max(0, 1 - .1 * k)), ('exp', A, lambda k: (2 / 3) ** k)]
    for i, (key, c, f) in enumerate(series):
        pts = ' '.join(f'{X(k / 4):.1f},{Y(floor + (1 - floor) * f(k / 4)):.1f}' for k in range(n * 4 + 1))
        g += f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="2.5"/>'
        ly = 20 + 0 * i
        lx = 20 + i * 195
        g += line(lx, ly - 4, lx + 22, ly - 4, c, 3) + t(lx + 28, ly, L[key], 13)
    g += t(x0, 40, L['y'], 12, 'start', MUTED) + t((x0 + x1) / 2, y1 + 38, L['x'], 13, 'middle', MUTED)
    save('decay', lang, 346, g)


def five(lang, L):
    g = box(20, 20, 560, 78, '#eaf3fd', B)
    g += t(300, 48, L['wf'], 17, 'middle', weight=700) + t(300, 72, L['wf2'], 13, 'middle', MUTED)
    for i, k in enumerate(('dev', 'adm', 'life')):
        x = 20 + i * 192
        g += box(x, 138, 176, 122, SOFT, LINE)
        g += t(x + 88, 168, L[k], 16, 'middle', weight=700) + t(x + 88, 192, L[k + '1'], 13, 'middle', B)
        g += t(x + 88, 220, L[k + '2'], 12, 'middle', MUTED) + t(x + 88, 240, L[k + '3'], 12, 'middle', MUTED)
        g += line(x + 88, 100, x + 88, 136, end=True) + line(x + 88, 262, x + 88, 298, end=True)
    g += box(20, 300, 560, 92, '#fdf1ea', O)
    g += t(300, 328, L['rp'], 17, 'middle', weight=700) + t(300, 352, L['rp2'], 13, 'middle', MUTED) + t(300, 374, L['rp3'], 13, 'middle', MUTED)
    g += box(20, 408, 560, 36, '#ffffff', MUTED, 18) + t(300, 431, L['shared'], 13, 'middle')
    save('five-lines', lang, 462, g)


def bean(lang, L):
    X = lambda v: 24 + 470 * v / 100
    g = box(20, 10, 14, 14, B, B, 3) + t(40, 22, L['alone'], 13) + box(220, 10, 14, 14, O, O, 3) + t(240, 22, L['with'], 13)
    y = 58
    for key, a, al, b, bl in (('cond', 94.9, '94.9%', 34.5, '<34.5%'), ('disp', 56.3, '56.3%', 44.2, '<44.2%')):
        g += t(24, y, L[key], 14, weight=700)
        for j, (v, lab, c) in enumerate(((a, al, B), (b, bl, O))):
            yy = y + 12 + j * 28
            g += box(24, yy, X(v) - 24, 24, c, c, 4) + t(X(v) + 8, yy + 17, lab, 14)
        y += 100
    g += line(24, 66, 24, y - 32, MUTED, 1)
    save('bean', lang, 250, g)


def metr(lang, L):
    zero, k = 390, 8
    g = line(zero, 36, zero, 200, MUTED, 1) + t(zero - 10, 22, L['faster'], 13, 'end', MUTED) + t(zero + 10, 22, L['slower'], 13, 'start', MUTED)
    for i, (key, v) in enumerate((('fore', -24), ('after', -20), ('meas', 19))):
        y = 52 + i * 50
        w = abs(v) * k
        x = zero - w if v < 0 else zero
        c = B if v < 0 else R
        g += box(x, y, w, 30, c, c, 4) + t(20, y + 20, L[key], 14, weight=700 if key == 'meas' else 400)
        g += t(zero + 8 if v < 0 else zero + w + 8, y + 20, f'{v:+d}%'.replace('-', '−'), 15, weight=700)
    g += t(300, 228, L['axis'], 13, 'middle', MUTED)
    save('metr', lang, 244, g)


def bastani(lang, L):
    zero, k = 150, 3
    g = box(20, 10, 14, 14, O, O, 3) + t(40, 22, 'GPT Base', 13) + box(140, 10, 14, 14, B, B, 3) + t(160, 22, 'GPT Tutor', 13)
    y = 58
    for key, vals in (('practice', ((48, '+48%', O), (127, '+127%', B))), ('exam', ((-17, '−17%', O), (0, L['par'], B)))):
        g += t(20, y, L[key], 14, weight=700)
        for j, (v, lab, c) in enumerate(vals):
            yy = y + 12 + j * 28
            w = abs(v) * k
            if v:
                g += box(zero if v > 0 else zero - w, yy, w, 24, c, c, 4)
            else:
                g += f'<circle cx="{zero}" cy="{yy + 12}" r="6" fill="{c}"/>'
            g += t(zero + (w if v > 0 else 0) + 12, yy + 17, lab, 14)
        y += 104
    g += line(zero, 66, zero, y - 36, MUTED, 1) + t(zero, y - 16, L['ctrl'], 12, 'middle', MUTED)
    save('bastani', lang, 270, g)


def nightly(lang, L):
    g = ''
    for i, (name, desc) in enumerate(L['steps']):
        y = 14 + i * 60
        gate = i == 5
        g += box(60, y, 520, 46, '#fdf1ea' if gate else SOFT, O if gate else LINE)
        g += f'<circle cx="84" cy="{y + 23}" r="13" fill="{B}"/>' + t(84, y + 28, str(i + 1), 13, 'middle', '#ffffff', 700)
        g += t(110, y + 28, name, 15, weight=700) + t(226, y + 28, desc, 13, color=MUTED)
        if i < 7:
            g += line(84, y + 46, 84, y + 60, end=True)
    g += f'<path d="M58 457 C20 457 20 457 20 420 L20 70 C20 37 30 37 57 37" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#a)"/>'
    g += f'<text transform="translate(14 250) rotate(-90)" font-size="12" text-anchor="middle" fill="{MUTED}">{L["next"]}</text>'
    save('nightly', lang, 494, g)


def chain(lang, L):
    g = box(20, 96, 100, 56, '#eaf3fd', B) + t(70, 130, L['you'], 16, 'middle', weight=700)
    g += box(222, 96, 110, 56, SOFT, LINE) + t(277, 130, L['agent'], 16, 'middle', weight=700)
    g += line(122, 124, 220, 124, end=True) + t(171, 114, L['deleg'], 12, 'middle', MUTED)
    for i, k in enumerate(('acct', 'funds', 'ppl')):
        y = 30 + i * 72
        g += box(440, y, 140, 48, '#fdf1ea', O) + t(510, y + 30, L[k], 15, 'middle')
        g += line(334, 124, 438, y + 24, end=True)
    g += f'<path d="M277 154 C277 216 70 216 70 156" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#a)"/>'
    g += t(174, 224, L['recover'], 12, 'middle', MUTED)
    g += t(20, 264, L['surface'], 13) + t(20, 286, L['blast'], 13) + t(20, 308, L['rec'], 13)
    save('delegation', lang, 326, g)


def cycle(lang, L):
    P = {'phone': (300, 44), 'addr': (478, 158), 'bank': (300, 272), 'id': (122, 158)}
    g = ''
    keys = list(P)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            (x1, y1), (x2, y2) = P[a], P[b]
            g += line(x1, y1, x2, y2, '#c4c4c4', 1.5, '4 4' if abs(keys.index(a) - keys.index(b)) == 2 else '')
    g += box(230, 136, 140, 44, '#ffffff', '#ffffff') + t(300, 163, L['mid'], 14, 'middle', MUTED, 700)
    for k, (x, y) in P.items():
        g += box(x - 82, y - 26, 164, 52, SOFT, B) + t(x, y + 5, L[k], 14, 'middle', weight=700)
    g += box(20, 320, 560, 62, '#eaf3fd', B) + t(300, 346, L['fix'], 14, 'middle', weight=700) + t(300, 369, L['fix2'], 13, 'middle', MUTED)
    save('first30', lang, 398, g)


TEXT = {
    'en': {
        decay: dict(pow='power law (−20%/doubling)', log='logarithmic (−0.1/doubling)', exp='exponential (×2/3/step)', floor='floor = the blank that stays', y='transfer loss (relative)', x='doublings of experience (exponential: Cantor-style steps)'),
        five: dict(wf='Workflow', wf2='rules · routing · permissions · nightly compression · safety and recovery', dev='Development', dev1='long context', dev2='code, experiments,', dev3='pull requests, contests', adm='Administration', adm1='short context', adm2='IDs, SIMs, accounts,', adm3='email, school', life='Life', life1='multimodal', life2='photos, maps, receipts,', life3='daily living, contacts', rp='Report (read-only, never acts outward)', rp2='outputs: calendar · analysis · watch', rp3='finance (read-only) · health · research and creative work', shared='shared by all: one ledger · three lanes · one skill library'),
        bean: dict(alone='model working alone', with_='', **{'with': 'participants using the model'}, cond='Identified relevant conditions', disp='Correct disposition'),
        metr: dict(faster='← faster with AI', slower='slower with AI →', fore='Forecast beforehand', after='Estimate afterwards', meas='Measured', axis='change in task completion time when AI was allowed'),
        bastani: dict(practice='Practice (with AI)', exam='Exam (without AI)', par='≈ 0 (matched control)', ctrl='0 = control group'),
        nightly: dict(next='next day', steps=[('Collect', 'read the day’s Task Records (read-only)'), ('Classify', 'group repeats; count rework rounds'), ('Compare', 'additions, contradictions, staleness'), ('Propose', 'incremental diffs, not full rewrites'), ('Regress', 'run each changed card’s verification task'), ('Gate', 'yellow: merge · permissions/budget/outbound: red'), ('Back up', 'local, second provider, offline copy'), ('Bookkeep', 'transfer loss, $/verified task, brief')]),
        chain: dict(you='You', agent='Agent', deleg='delegate', acct='Accounts', funds='Funds', ppl='Other people', recover='regain control', surface='Attack surface: everything the agent can touch', blast='Blast radius: the credentials and permissions you hand it', rec='Recoverability: can you show “I am me” and take control back?'),
        cycle: dict(phone='Phone number', addr='Registered address', bank='Bank account', id='ID / residence card', mid='first 30 days', fix='Break it: start from roots that depend on nothing', fix2='passport · admission letter · border-issued card or e-permit'),
    },
    'zh': {
        decay: dict(pow='幂律（每翻倍降 20%）', log='对数（每翻倍降 0.1）', exp='指数（每步 ×2/3）', floor='地板 = 始终留下的空白', y='传输损失（相对值）', x='经验翻倍次数（指数曲线按康托尔集的步数）'),
        five: dict(wf='工作流', wf2='规矩 · 路由 · 权限 · 夜间压缩 · 安全与恢复', dev='开发', dev1='长上下文', dev2='代码、实验、', dev3='开源 PR、比赛', adm='行政', adm1='短上下文', adm2='证件、号码、开户、', adm3='邮箱、学校事务', life='生活', life1='多模态', life2='照片、地图、票据，', life3='衣食住行、联系人', rp='报告（只读，不对外动手）', rp2='三类产出：calendar · analysis · watch', rp3='财务（只读） · 健康 · 研究与创作', shared='全部共用：一本账 · 三道闸 · 一个技能库'),
        bean: dict(alone='模型单独作答', **{'with': '参与者借助模型'}, cond='识别出相关病症', disp='处置建议正确'),
        metr: dict(faster='← 用 AI 更快', slower='用 AI 更慢 →', fore='事前预测', after='事后自评', meas='实际测得', axis='允许使用 AI 时任务完成时间的变化'),
        bastani: dict(practice='练习（可用 AI）', exam='考试（不可用 AI）', par='≈ 0（与对照组持平）', ctrl='0 = 对照组'),
        nightly: dict(next='次日', steps=[('收集', '只读接入当天的全部任务记录'), ('归类', '归并重复任务，记次数与返工轮数'), ('对照', '找出新增、矛盾与过时之处'), ('提议', '只写增量差异，不整篇重写'), ('回归', '运行每张改动技能卡的验证任务'), ('过闸', '黄闸合并；权限、预算、对外通信转红闸'), ('备份', '本地、另一家服务商、离线副本'), ('记账', '传输损失、$/经验证任务、晨报一行')]),
        chain: dict(you='你', agent='代理', deleg='委托', acct='账户', funds='资金', ppl='他人', recover='夺回控制权', surface='攻击面：代理能碰到的一切', blast='爆炸半径：你交给它的凭证与权限', rec='可恢复性：出事后能否证明“我是我”并收回控制'),
        cycle: dict(phone='手机号', addr='住址登记', bank='银行账户', id='身份／居留证件', mid='落地头 30 天', fix='破环：先从不依赖任何东西的根开始', fix2='护照 · 录取通知书 · 入境时发的卡或电子许可'),
    },
}

for lang, groups in TEXT.items():
    for fn, L in groups.items():
        fn(lang, L)

# name -> (file pattern, caption en, caption zh). "{l}" in a file name becomes en/zh.
C = {
    # slots already marked in the article, in order of appearance
    'arsenal': ('arsenal.webp', 'Canaletto, *View of the Entrance to the Arsenal* (1732), the Venetian Arsenal. Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:View_of_the_entrance_to_the_Arsenal_by_Canaletto,_1732.jpg).', '卡纳莱托《军械库入口景色》（1732），画的是威尼斯军械库。公有领域，来自 [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:View_of_the_entrance_to_the_Arsenal_by_Canaletto,_1732.jpg)。'),
    'decay': ('decay-{l}.svg', 'Schematic, not empirical data: three readings of a “log-scale” decline, each above a floor that never reaches zero (floor drawn at 0.15 for illustration).', '示意图，非实测数据：“对数尺度下降”的三种读法，都压在一个不为零的地板之上（地板画在 0.15 只为示意）。'),
    'tycho': ('tycho.webp', 'Tycho Brahe’s mural quadrant at Uraniborg, from *Astronomiae instauratae mechanica* (1598). Kepler later compressed these observations into the laws of planetary motion. Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Tycho-Brahe-Mural-Quadrant.jpg).', '第谷·布拉赫在天堡的墙式象限仪，出自 *Astronomiae instauratae mechanica*（1598）。这些观测后来被开普勒压缩成行星运动定律。公有领域，来自 [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Tycho-Brahe-Mural-Quadrant.jpg)。'),
    'five': ('five-lines-{l}.svg', 'The five-line (3 + 2) layout of permanent sessions (author’s schematic).', '常驻 session 的五线（3 + 2）结构（作者示意图）。'),
    'jacquard': ('jacquard.webp', 'Punched cards of a Jacquard loom: a craft pattern compressed into replaceable cards. Photo: George H. Williams, 2004, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Jacquard.loom.cards.jpg).', '提花机的打孔卡：手艺的花样被压缩成可更换的卡片。摄影：George H. Williams，2004，公有领域，来自 [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Jacquard.loom.cards.jpg)。'),
    'bean': ('bean-{l}.svg', 'Redrawn from the abstract of Bean et al. ([arXiv 2504.18919](https://arxiv.org/abs/2504.18919)). The two participant figures are upper bounds.', '据 Bean 等人摘要数字重绘（[arXiv 2504.18919](https://arxiv.org/abs/2504.18919)）。参与者的两个数字是上限。'),
    'metr': ('metr-{l}.svg', 'Redrawn from the abstract of Becker et al. (METR, [arXiv 2507.09089](https://arxiv.org/abs/2507.09089)): 16 developers, 246 tasks.', '据 Becker 等人摘要数字重绘（METR，[arXiv 2507.09089](https://arxiv.org/abs/2507.09089)）：16 名开发者，246 个任务。'),
    'bastani': ('bastani-{l}.svg', 'Redrawn from the figures reported by Bastani et al. ([PNAS 2025](https://doi.org/10.1073/pnas.2422633122)), relative to the control group.', '据 Bastani 等人报告的数字重绘（[PNAS 2025](https://doi.org/10.1073/pnas.2422633122)），均相对对照组。'),
    'nightly': ('nightly-{l}.svg', 'The eight-step nightly compression pipeline (author’s schematic).', '夜间压缩流水线的八个步骤（作者示意图）。'),
    # extra diagrams
    'chain': ('delegation-{l}.svg', 'The delegation chain at the scale of one life (author’s schematic).', '一个人尺度上的委托链（作者示意图）。'),
    'first30': ('first30-{l}.svg', 'The first-30-days dependency cycle; which item blocks which differs by destination (author’s schematic).', '落地头 30 天的依赖环；谁卡住谁因目的地而异（作者示意图）。'),
}
SLOTS = ['arsenal', 'decay', 'tycho', 'five', 'jacquard', 'bean', 'metr', 'bastani', 'nightly']
# heading prefix (English) after which each extra figure goes
EXTRA = {'§3 ': 'chain', 'Breaking the 30-day': 'first30'}


# ---- diagrams for the 2026-12-13 sections ----
def floorplot(lang, L):
    x0, x1, y0, y1, n = 58, 560, 56, 290, 8
    X = lambda k: x0 + (x1 - x0) * k / n
    Y = lambda v: y1 - (y1 - y0) * v / 20
    g = ''.join(line(x0, Y(v), x1, Y(v), '#ececec', 1) + t(x0 - 8, Y(v) + 4, f'{v}%', 12, 'end', MUTED) for v in (0, 5, 10, 15, 20))
    g += ''.join(t(X(k), y1 + 18, str(k), 12, 'middle', MUTED) for k in range(n + 1))
    g += line(x0, Y(4), x1, Y(4), MUTED, 1.5, '5 4') + t(x1, Y(4) - 8, L['floor'], 12, 'end', MUTED)
    for i, (key, c, f) in enumerate((('corr', B, lambda k: 4 + 16 * .3 ** k), ('ind', O, lambda k: 20 * .3 ** k))):
        g += f'<polyline points="{" ".join(f"{X(k):.1f},{Y(f(k)):.1f}" for k in range(n + 1))}" fill="none" stroke="{c}" stroke-width="2.5"/>'
        g += ''.join(f'<circle cx="{X(k):.1f}" cy="{Y(f(k)):.1f}" r="4" fill="{c}" stroke="#ffffff" stroke-width="2"/>' for k in range(n + 1))
        g += line(20 + i * 280, 16, 42 + i * 280, 16, c, 3) + t(48 + i * 280, 20, L[key], 13)
    g += t(X(1) + 8, Y(8.8) - 6, '8.8%', 13) + t(X(2) + 4, Y(5.44) - 10, '5.4%', 13) + t(X(1) - 8, Y(6) + 6, '6.0%', 13, 'end') + t(X(2) + 6, Y(1.8) - 6, '1.8%', 13)
    g += t(x0, 42, L['y'], 12, 'start', MUTED) + t((x0 + x1) / 2, y1 + 40, L['x'], 13, 'middle', MUTED)
    save('floor', lang, 338, g)


def tree(lang, L):
    g = box(12, 12, 576, 150, '#eaf3fd', '#eaf3fd') + t(24, 34, L['approve'], 12, 'start', B)
    def node(cx, y, w, s, fill='#ffffff', stroke=LINE, size=14):
        return box(cx - w / 2, y, w, 36, fill, stroke) + t(cx, y + 23, s, size, 'middle', weight=700)
    xs = (78, 226, 374, 522)
    g += ''.join(line(300, 76, x, 112) for x in xs) + node(300, 42, 190, L['top'], '#ffffff', B)
    g += ''.join(node(x, 112, 124, s) for x, s in zip(xs, ('company', 'github', 'research', 'career')))
    g += line(226, 150, 140, 196) + line(226, 150, 290, 196) + line(374, 150, 470, 196)
    g += node(140, 196, 130, '#comm', SOFT) + node(290, 196, 130, '#inference', SOFT) + node(470, 196, 130, '#learn', SOFT)
    g += line(140, 232, 112, 268) + line(290, 232, 372, 268)
    g += node(112, 268, 180, '##comm/uccl', SOFT, LINE, 13) + node(372, 268, 250, '##inference/flashattention', SOFT, LINE, 13)
    g += t(300, 336, L['files'], 13, 'middle', MUTED)
    save('tree', lang, 352, g)


def review(lang, L):
    g = ''
    for i, (name, desc) in enumerate(L['steps']):
        y = 14 + i * 62
        gate = i == 4
        g += box(52, y, 536, 48, '#fdf1ea' if gate else SOFT, O if gate else LINE)
        g += f'<circle cx="76" cy="{y + 24}" r="13" fill="{B}"/>' + t(76, y + 29, str(i + 1), 13, 'middle', '#ffffff', 700)
        g += t(100, y + 29, name, 14, weight=700) + t(L['dx'], y + 29, desc, L['fs'], color=MUTED)
        if i < len(L['steps']) - 1:
            g += line(76, y + 48, 76, y + 62, end=True)
    g += f'<path d="M50 286 C28 286 28 270 28 250 L28 130 C28 108 32 100 50 100" fill="none" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#a)"/>'
    g += f'<text transform="translate(18 193) rotate(-90)" font-size="12" text-anchor="middle" fill="{MUTED}">{L["void"]}</text>'
    save('review', lang, 388, g)


floorplot('zh', dict(corr='含 4% 同源错误', ind='假如错误完全独立', floor='同源地板 4%', y='残余错误率', x='独立验证轮数'))
floorplot('en', dict(corr='with a 4% shared blind spot', ind='if errors were fully independent', floor='shared floor 4%', y='residual failure rate', x='rounds of independent verification'))
tree('zh', dict(approve='我只在这两层看和批', top='总会话', files='下两层把状态写进文件，由上级读取'))
tree('en', dict(approve='I review and approve only in these two layers', top='Top session', files='The two lower layers write status to files for their parents to read'))
review('zh', dict(dx=196, fs=13, void='代码一改，记录作废', steps=[('备分支', '项目会话备好提交、说明和测试结果'), ('自动评审', '跑代码评审，修掉真问题'), ('实机验证', '没写代码的子代理在真实硬件上跑，记录绑定提交号'), ('逐层上收', '按高风险、低风险两组讲红绿 diff'), ('我批准', '页面同意＋终端命令；改了代码要重报'), ('开 PR', '钩子核对验证记录后放行，错开时间发')]))
review('en', dict(dx=272, fs=11, void='new code voids the record', steps=[('Prepare', 'commits, description and test results'), ('Automated review', 'run code review, fix the real issues'), ('Real-hardware check', 'by a sub-agent that did not write it; tied to the commit'), ('Escalate', 'high-risk and low-risk groups, with red-green diffs'), ('I approve', 'yes on page and terminal; report again if code changes'), ('Open the PR', 'a hook checks the record; PRs are staggered')]))

def wake(lang, L):
    g = box(200, 14, 200, 36, '#fdf1ea', O, 18) + t(300, 37, L['timer'], 14, 'middle', weight=700)
    for i, k in enumerate(('rp', 'life')):
        x = 60 + i * 250
        g += line(300, 50, x + 115, 82, end=True) + box(x, 84, 230, 68, '#fdf1ea', O)
        g += t(x + 115, 111, L[k], 16, 'middle', weight=700) + t(x + 115, 134, L[k + '2'], 12, 'middle', MUTED)
        g += line(x + 115, 154, x + 115, 184, start=True, end=True)
    g += box(20, 186, 560, 42) + t(300, 212, L['files'], 14, 'middle')
    for i, k in enumerate(('top', 'dev', 'adm', 'wf')):
        x = 20 + i * 142
        g += line(x + 67, 230, x + 67, 260, start=True, end=True) + box(x, 262, 134, 72, '#eaf3fd', B)
        g += t(x + 67, 292, L[k], 15, 'middle', weight=700) + t(x + 67, 315, L[k + '2'], 11, 'middle', MUTED)
        g += line(300, 372, x + 67, 336, end=True)
    g += box(200, 372, 200, 36, '#eaf3fd', B, 18) + t(300, 395, L['me'], 14, 'middle', weight=700)
    save('wake', lang, 422, g)


wake('zh', dict(timer='定时器', rp='报告线', rp2='汇报 · 盯价 · 清理 · 盯盘', life='生活线', life2='灵感推送', files='状态都落在文件里：章程 · 卡片 · 记录', top='总会话', top2='只回消息', dev='开发线', dev2='含下面各级', adm='行政线', adm2='汇总页要时出', wf='工作流', wf2='改规矩', me='我发消息或口令'))
wake('en', dict(timer='Timers', rp='Report', rp2='reports · prices · cleanup · disk', life='Life', life2='inspiration pushes', files='All state sits in files: charters · cards · records', top='Top session', top2='replies only', dev='Development', dev2='and all below', adm='Administration', adm2='pages on request', wf='Workflow', wf2='changes rules', me='My message or phrase'))

C.update({
    'wake': ('wake-{l}.svg', 'Who wakes on a timer and who waits for my message (author’s schematic).', '谁按钟点自己动，谁等我开口（作者示意图）。'),
    'bells': ('bells.webp', 'Renata3, *Bells in the servant quarters, Liberty Hall Museum, Union, New Jersey* (2021). A rope pulled in one room rang its own bell, and only then did someone set out. CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Liberty_Hall_Museum._Union,_NJ._Servant_bells._20210905_%2831%29.jpg).', 'Renata3《Liberty Hall 博物馆仆人房的铃》（2021，美国新泽西州 Union）。哪间房拉绳，对应的铃才响，人才动身。CC BY-SA 4.0，来自 [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Liberty_Hall_Museum._Union,_NJ._Servant_bells._20210905_%2831%29.jpg)。'),
    'floor': ('floor-{l}.svg', 'Computed from the assumed parameters in this section (not measured): residual failure rate as verification rounds are added.', '按本节假设参数算出（非实测）：增加验证轮数时的残余错误率。'),
    'tree': ('tree-{l}.svg', 'The session hierarchy, with a few branches shown (author’s schematic).', 'session 层级，只画出几条分支（作者示意图）。'),
    'review': ('review-{l}.svg', 'The review flow before a pull request is opened (author’s schematic).', '开 PR 之前的评审流程（作者示意图）。'),
})
# start of an English block -> figure placed after that block
AFTER = {'Cheaper inference makes verification affordable': 'floor', 'Under the development line, one top-level session': 'tree', 'The code review flow is even tighter': 'review', 'The review flow settles how things go out': 'wake', 'The reason for dropping the rest': 'bells'}
