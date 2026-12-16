"""Six figures for the rewritten §6-§8 (2026-12-16), same frame and palette as figs_v2.py.

Every number and label comes from the article text. Output: figs/v2/<name>-<en|zh>.svg.
Running this also re-runs figs_v2.py.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
exec(compile(open(f'{HERE}/figs_v2.py', encoding='utf-8').read(), 'figs_v2.py', 'exec'),
     g := {'__name__': 'figs_v2', '__file__': f'{HERE}/figs_v2.py'})
save, t, ml, box, line = (g[k] for k in ('save', 't', 'ml', 'box', 'line'))
V, C, G, VL, CL, GL, INK, MUTED, LINE, SOFT, PANEL = (g[k] for k in ('V', 'C', 'G', 'VL', 'CL', 'GL', 'INK', 'MUTED', 'LINE', 'SOFT', 'PANEL'))
RED, REDL, AMB, AMBL = '#b23a2e', '#f6dcd8', '#a87d12', '#f6ecc6'


def rentown(lang, L):
    """Daily cost in euros: the six cloud and local options of the worked example."""
    x0, k = 252, 46
    s = t(0, 16, L['cloud'], 16, weight=700)
    y = 30
    for lab, v in zip(L['rows'], (0.15, 0.75, 2.25, 0.67, 6.00)):
        s += t(0, y + 17, lab, 14) + box(x0, y, v * k, 24, V, V, 3, 0) + t(x0 + v * k + 8, y + 18, f'€{v:.2f}', 14, weight=700)
        y += 34
    s += t(0, y + 24, L['own'], 16, weight=700)
    y += 38
    for lab, v in zip(L['rows2'], (1.92, 0.07)):
        s += t(0, y + 17, lab, 14) + box(x0, y, max(v * k, 3), 24, G, G, 2, 0) + t(x0 + max(v * k, 3) + 8, y + 18, f'€{v:.2f}', 14, weight=700)
        y += 34
    s += line(x0 + 1.92 * k, 24, x0 + 1.92 * k, y - 68, INK, 1.4, '5 4') + line(x0 + 1.92 * k, y - 44, x0 + 1.92 * k, y - 36, INK, 1.4, '5 4')
    s += t(x0 + 1.92 * k + 6, 16, L['ref'], 13, color=MUTED) + t(0, y + 14, L['foot'], 13, color=MUTED)
    save('rentown', lang, y + 20, s)


def attention(lang, L):
    s = ''
    for i, (head, body, note) in enumerate(L['cols']):
        x = i * 207
        fill, st = ((SOFT, LINE), (VL, V), (PANEL, LINE))[i]
        s += box(x, 0, 186, 190, fill, st, 9, 2 if i == 1 else 1.2)
        s += t(x + 93, 34, head, 16, 'middle', weight=700) + ml(x + 93, 74, body, 14.5, 'middle') + ml(x + 93, 146, note, 13.5, 'middle', MUTED)
    s += f'<path d="M300 194v20h207v-18" fill="none" stroke="{MUTED}" stroke-width="1.5" marker-end="url(#a)"/>'
    s += t(403, 236, L['arrow'], 14, 'middle')
    save('attention', lang, 244, s)


def central(lang, L):
    s = ''
    for x, y in ((0, 0), (420, 0), (0, 268), (420, 268)):
        s += line(x + 90, y + 40, 300, 170, LINE, 1.6)
    s += box(186, 90, 228, 160, VL, V, 12, 2) + t(300, 118, L['one'], 16, 'middle', weight=700)
    s += ml(300, 146, L['core'], 14, 'middle', lh=1.75)
    for (x, y), (head, sub) in zip(((0, 0), (420, 0), (0, 268), (420, 268)), L['out']):
        s += box(x, y, 180, 76, GL, G, 9) + t(x + 90, y + 30, head, 15, 'middle', weight=700) + t(x + 90, y + 55, sub, 13, 'middle', MUTED)
    s += t(300, 366, L['foot'], 14, 'middle', weight=700)
    save('central', lang, 374, s)


def recovery(lang, L):
    s = t(130, 18, L['bad'], 16, 'middle', RED, 700) + t(456, 18, L['good'], 16, 'middle', G, 700) + line(294, 4, 294, 290, LINE, 1.2)
    s += box(50, 44, 160, 48, REDL, RED) + t(130, 74, L['mail'], 15, 'middle', weight=700)
    s += box(50, 196, 160, 48, REDL, RED) + t(130, 226, L['vault'], 15, 'middle', weight=700)
    s += f'<path d="M62 94C28 122 28 166 62 192" fill="none" stroke="{RED}" stroke-width="2" marker-end="url(#a)"/>'
    s += f'<path d="M198 194C232 166 232 122 198 96" fill="none" stroke="{RED}" stroke-width="2" marker-end="url(#a)"/>'
    s += t(130, 149, L['rec'], 13.5, 'middle', MUTED) + ml(130, 270, L['badn'], 13.5, 'middle')
    for y, lab, fill, st in ((44, L['other'], PANEL, LINE), (120, L['vault'], PANEL, LINE), (196, L['root'], GL, G)):
        s += box(346, y, 220, 48, fill, st, 8, 2 if fill == GL else 1.2) + t(456, y + 30, lab, 15, 'middle', weight=700)
    s += line(456, 194, 456, 172, end=True) + line(456, 118, 456, 96, end=True)
    s += ml(456, 270, L['goodn'], 13.5, 'middle')
    save('recovery', lang, 292, s)


def trifecta(lang, L):
    s = ''
    for (cx, cy), col in (((244, 132), V), ((356, 132), C), ((300, 232), G)):
        s += f'<circle cx="{cx}" cy="{cy}" r="112" fill="{col}" fill-opacity="0.13" stroke="{col}" stroke-width="2"/>'
    s += ml(196, 98, L['a'], 14.5, 'middle', weight=700) + ml(404, 98, L['b'], 14.5, 'middle', weight=700) + ml(300, 286, L['c'], 14.5, 'middle', weight=700)
    s += ml(300, 162, L['mid'], 14, 'middle', RED, 700)
    s += t(300, 372, L['rule'], 15, 'middle', weight=700)
    save('trifecta', lang, 378, s)


def gates(lang, L):
    s = ''
    for i, ((head, what, when), (fill, st)) in enumerate(zip(L['rows'], ((GL, G), (AMBL, AMB), (REDL, RED)))):
        y = i * 86
        s += box(0, y, 600, 74, fill, st, 9, 1.6) + t(18, y + 44, head, 18, color=st, weight=700)
        s += t(124, y + 32, what, 15, weight=700) + t(124, y + 56, when, 13.5, color=MUTED)
    save('gates', lang, 246, s)


D = {
    'en': {
        rentown: dict(cloud='Cloud, € per day', own='Own hardware, € per day', ref='new machine €1.92',
                      rows=['Pay per use, €1 per 1M tokens', 'Pay per use, €5 per 1M tokens', 'Pay per use, €15 per 1M tokens', 'Subscription, €20 a month', 'Subscription, €180 a month'],
                      rows2=['New €2,500 machine', 'Machine you already own'], foot='30 tasks a day, 5,000 tokens each. The last row counts inference power only.'),
        attention: dict(cols=[('A · Unknowns', ['Judgement, values', 'and courage'], ['Can’t be', 'outsourced']),
                              ('B · Datafication', ['Ledgers, automations,', 'backups'], ['Costs effort', 'up front']),
                              ('C · Routine', ['Repetitive', 'daily chores'], ['Should keep', 'shrinking'])],
                        arrow='B is how C shrinks'),
        central: dict(one='Kept in one place', core=['One approval device', 'The ledger', 'The key vault', 'One backup phone'],
                     out=[('Storage', 'clouds + an offline copy'), ('Channels', 'several ways to reach'), ('Agent providers', 'more than one'), ('Server regions', 'more than one')],
                     foot='Everything that stores or carries is spread out'),
        recovery: dict(bad='A cycle', good='A root outside', mail='Email account', vault='Password vault', rec='each recovers the other', badn=['Lose one and', 'both stay locked'],
                       other='Email and other accounts', root='Paper, hardware, people', goodn=['The root can’t be locked', 'from inside the system']),
        trifecta: dict(a=['Access to', 'private data'], b=['Exposure to', 'untrusted content'], c=['Can communicate', 'externally'], mid=['Injection can', 'leak data'],
                       rule='Never give one agent all three'),
        gates: dict(rows=[('Green', 'Execute automatically, spot-check afterwards', 'Recorded and reversible'),
                          ('Yellow', 'Execute with evidence attached, review in batches', 'Recorded, partly reversible or small blast radius'),
                          ('Red', 'A person approves before it runs', 'Irreversible, or large blast radius')]),
    },
    'zh': {
        rentown: dict(cloud='云端，每天（欧元）', own='自己的硬件，每天（欧元）', ref='买新机 €1.92',
                      rows=['按量，每百万 token €1', '按量，每百万 token €5', '按量，每百万 token €15', '订阅，每月 €20', '订阅，每月 €180'],
                      rows2=['新买 2500 欧元的机器', '手头已有的机器'], foot='每天 30 项任务，每项 5000 token。最后一行只算推理电费。'),
        attention: dict(cols=[('A · 绝对未知', ['判断、价值', '与勇气'], ['不能外包']),
                              ('B · 数据化投入', ['台账、自动化、', '备份'], ['需要前期投入']),
                              ('C · 经验执行', ['重复的', '日常杂务'], ['应当不断缩小'])],
                        arrow='C 靠 B 来缩小'),
        central: dict(one='放在一处', core=['一台主审批设备', '台账', '密钥库', '一台备用机'],
                     out=[('存储', '多个云盘 + 离线副本'), ('通信渠道', '不止一条'), ('agent 供应商', '不止一家'), ('服务器区域', '不止一个')],
                     foot='凡是负责存储和传送的，都分散'),
        recovery: dict(bad='有环', good='根在系统之外', mail='邮箱', vault='密码库', rec='互相用来恢复', badn=['丢了一个，', '两个都锁死'],
                       other='邮箱和其他账号', root='纸、硬件、可信的人', goodn=['根不会从系统内部', '被一起锁住']),
        trifecta: dict(a=['能访问', '私人数据'], b=['会接触', '不可信内容'], c=['能对外', '通信'], mid=['一次注入就', '可能外泄'],
                       rule='绝不让一个 agent 三样都有'),
        gates: dict(rows=[('绿闸', '自动执行，事后抽查', '可数据化且可逆'),
                          ('黄闸', '自动执行并附证据，定期批量复核', '可数据化、半可逆或影响半径小'),
                          ('红闸', '执行前必须人工批准', '不可逆，或影响半径大')]),
    },
}
for lang, d in D.items():
    for fn, L in d.items():
        fn(lang, L)
print('§6-§8 figures done')
