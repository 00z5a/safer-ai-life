# The Art of Progress and Prudence: How to improve real life experience with more secure AI — companion files

This repository goes with the article "The Art of Progress and Prudence: How to improve real life experience with more secure AI". It holds the article, the scripts that draw its diagrams, and a cleaned set of the working rules that the article describes.

The rules come from one person's setup. They are templates, not a product.

## Status

- The charters in `system/charters/` are drafts. Not all of them were run. Where a charter lists timers, treat them as proposals.
- The charters were first written for a layout with seven lines. The current rules in `system/AGENTS.md` use five lines (3 + 2). The charters here were rewritten for five lines, but they are still templates. Where a charter and `AGENTS.md` disagree, `AGENTS.md` wins.
- Some checks in `system/mistakes-to-checks.md` were wired into the author's setup. Each row says how far it got. One was installed but never run with the real tool.
- The model step of the nightly pipeline had one small test: four runs with one model.
- None of this is proven. Nothing here shows that the setup makes anyone safe. Test anything you take from it.

## Layout

    article/    the article in English and Chinese, plus its figures
    figures/    scripts that draw the diagrams
    system/     the templates
      AGENTS.md                  rules every agent reads first
      charters/                  one charter per line or part
        life.md  admin.md  dev.md          the three execution units
        workflow.md  nightly-compress.md   the upper layer and its nightly part
        report.md                          the lower layer
      mistakes-to-checks.md      how repeated mistakes become checks

Start with `system/AGENTS.md`. Then read the charters for the lines you want. Then read `mistakes-to-checks.md`.

Photos and artworks under `article/figs/` keep their own licences; each caption in the article names the author, licence and source.

## Where each file appears in the article

| File | Article sections |
| --- | --- |
| `system/AGENTS.md` | §8.1, §8.2, §8.7, §8.8, §8.10, §8.11, §11, §11.1 |
| `system/charters/life.md` | §7.2, §8, §8.4, §9 |
| `system/charters/admin.md` | §8, §8.4, §9.1, §9.2 |
| `system/charters/dev.md` | §8.4, §8.6 |
| `system/charters/workflow.md` | §4.2, §8.1, §8.5, §8.6, §10, §11 |
| `system/charters/nightly-compress.md` | §4.2, §8.1, §8.5, §8.6 |
| `system/charters/report.md` | §8.3 |
| `system/mistakes-to-checks.md` | §8.9 |

## What was removed, and why

This is a public repository. The original files were private working notes. Everything below was taken out. None of it helps a reader. Some of it would expose the author or help an attacker.

- Names, handles, account names, mail addresses, domains, key fingerprints, session and job ids.
- Machine and host names, compute boxes, network addresses, home-folder and cloud-account paths.
- Where the author lives, the institutions the author belongs to, and any personal status.
- Shops and platforms the author uses, travel routes, prices, plans, spending and balances. Budget figures in the charters are now placeholders.
- Names of other people, projects, PR numbers and contests.
- Anything about the author's accounts: recovery methods, where codes or keys are kept, data settings.
- Vendor model names. They are now "session model" and "advisor model".
- Dates of single decisions and the author's quoted words. Only the rules stay.
- Literature references inside the charters. The article has them; each charter points to its sections instead.
- The scripts the rules call (sync check, PR queue, lint, page builder, Apply service, structure tool, rental). They were tied to one person's machines and accounts. The files say what each one must check, so you can write your own.

## Placeholders

- `<your cap>`, `<cap>`, `<threshold>`: your own numbers.
- `<session model, effort>`, `<advisor model, ...>`: your own vendors.
- Folders such as `ledger/life/` or `records/<line>/` are relative examples.

## 中文说明

本仓库是文章《进步与审慎的艺术：如何用更安全的 AI 改善真实生活体验》的配套材料。

- `article/`：文章的英文版和中文版，以及配图。
- `figures/`：画图的脚本。
- `system/`：模板。先读 `AGENTS.md`，再按需读 `charters/` 里的章程，最后读 `mistakes-to-checks.md`。

章程是草稿，没有全部运行过；里面列的定时触发只是提议。章程最初按“七条线”写，现行规则是五条线（3 + 2）。这里已按五条线改写，仍是模板；与 `AGENTS.md` 冲突时以 `AGENTS.md` 为准。这套做法没有被证明能让人更安全，拿去用请自己验证。

公开前删掉了：人名、账号、邮箱、域名、密钥指纹、会话编号、机器名、地址和个人路径、所在地与所属机构、个人身份情况、常用商家与平台、行程、价格、订阅与开销、他人和项目的名字、PR 编号、比赛名、账号的恢复方式、密钥和恢复码的存放位置、账号的数据设置。模型名换成“会话模型”“顾问模型”，预算数字换成占位符，规则里调用的脚本没有附上。这些内容对读者没用，有的还会暴露作者或方便攻击。
