# The Art of Progress and Prudence: How to improve real life experience with more secure AI

## §0 Preface

On Friday, 11 December 2026, I passed an internship interview with Inferact, the startup founded by the creators of vLLM. I am a first-year undergraduate. In the run-up to the interview I kept returning to a line George Washington wrote in December 1776, in a draft of a letter to his brother John Augustine, a week before he crossed the Delaware: “No man, I believe, ever had a greater choice of difficulties and less means to extricate himself from them.” His army was dissolving as short enlistments ran out. A student’s schedule is not a war. What stayed with me is the shape of the problem: many separate obligations arriving at once, and too few hands to clear them.

![Emanuel Leutze, Washington Crossing the Delaware (1851)](figs/n02-washington-crossing-the-delaware.webp)
*Washington wrote the line quoted above a week before this crossing in December 1776. Emanuel Leutze, Washington Crossing the Delaware (1851), Metropolitan Museum of Art. Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Washington_Crossing_the_Delaware_by_Emanuel_Leutze,_MMA-NYC,_1851.jpg).*

That shape is my ordinary week. I study at the University of Tübingen and travel back and forth between China and Germany. Alongside my coursework I build apps, work on quantitative projects, write GPU kernels, send pull requests to open-source projects such as DeepSpeed, and enter data science competitions. I also keep bank accounts, phone numbers, IDs and paperwork alive in two countries, and I make room for cosplay. How does one person keep all of that running?

At first, I didn’t. In my first two months in Tübingen I failed courses and missed exams, and even eating properly and staying warm were a matter of making do. The same two months brought the interview with Inferact, contributions to Linux, and several papers submitted to MLSys and OSDI. Effort could carry one project forward while something basic slipped elsewhere.

What I needed was a system that could hold all of it. Each part of my life now has its own AI session that carries the routine work, and the decisions stay with me. This essay describes that system and how I try to make it safe. By safe I don’t mean free of risk. I mean that the damage from a failure is bounded, that I can recover from it, and that I can see afterwards what happened.

Three sessions do the work, divided by the kind of context they carry: development (long context), administration (short context) and life (photos, maps and other media). A workflow layer sits above them and improves the rules they follow. A reporting layer sits below them and checks the results through three kinds of report: calendar, analysis and watch.

Cost is part of the design, so I owe Google’s Black Friday offer a word of thanks. In November 2026 Google halved the first year of Google AI Pro for existing subscribers, which in Germany meant €109.99 instead of €219.99. Much of the long thinking and research in this workflow now goes to Gemini. At that price, a student can spend AI on checking the work and keeping backups, as well as on going faster.

The agent framework this essay describes is open source on [GitHub](https://github.com/00z5a/safer-ai-life).

## Summary

No AI system can be made absolutely safe. What one person can build is relative safety. The main points are:

- **Guarantees have to come from outside the model.** Nobody can yet verify how a large model will behave on every input, so nobody can certify what it will never do. We can limit what it touches, make its actions reversible, and keep copies and records (§1, §3).
- **How digital a task is doesn’t tell you whether it is irreversible.** A bank transfer is fully digital and can’t be taken back. Tasks like that need review before they happen (§5).
- **Review only helps if the judgement is your own.** In a study of 50 analysts by Anthropic, choices matched the lean secretly assigned to the analyst’s AI agent 86% of the time. With no influence, about 50% would be expected (§5).
- **The promise covers the second attempt, not the first.** Every failure goes into a ledger and becomes a check that runs before the next try (§5, §10).
- **Falling token prices should pay for checking.** The savings go to redundancy and verification, and not to more intelligence than a task needs (§6).
- **Records should tie a person more closely to the people around them.** They are there to help someone keep their commitments, and not to help them live detached from any one place (§12, §13).

Four properties sit behind these points. A safe system is **recoverable** (the same cause doesn’t defeat it twice), **affordable** (checking is paid for by falling prices), **visible** (I can reconstruct what happened without watching every step) and **embedded** (it ties a person into everyday life with others).

### The same four moves at every scale

The essay keeps repeating four moves: name what can’t be known, turn the other unknowns into knowledge, make failure recoverable, and leave the rest blank while saying so. They apply to an era and to a single click by an agent, and to everything in between (Table A0 in the appendix lists what each move means at each scale).

![Six nested scales, from an era down to a single action, each marked with the same four moves](figs/v2/moves-en.svg)
*The same four moves repeat at six scales. The fourth is drawn hollow because something stays unknown at every scale, however carefully the first three are done.*

I can’t prove this structure mathematically. I can show that the four moves hold at each scale, and that something is left over each time. The Cantor set is a useful picture of that, and only a picture. Each step removes the middle third of every segment. The total length shrinks toward zero as $(2/3)^n$, yet the set never becomes empty, and each half of it is a scaled copy of the whole. The blank in this essay has that shape: we can keep making it smaller, and it never disappears.

![The first five steps of the Cantor set; the remaining length falls from 100% to 13%](figs/v2/cantor-en.svg)
*After five steps of the Cantor construction, 13% of the original length is left. The length tends to zero and the set is never empty.*

### How the essay is organised

Part I (§1–§4) covers the premises: why absolute safety is out of reach, where relative safety comes from, what it looks like for one person, and which unknowns can be reduced. Part II (§5–§7) covers the mechanisms: reversibility, the price of safety, and how attention compounds. Part III (§8–§11) builds the system, from identity and backups to drills and review screens. Part IV (§12–§14) covers ethics and the interface, and ends with what has to stay blank. An appendix holds the reference tables.

**Dates and evidence.** Prices, rules and limits are snapshots of the linked pages, mostly read on 8–9 December 2026, so check the source before acting on any of them. Many of the research figures come from preprints or from the authors’ own simulators and benchmarks, and I read some of them only as abstracts or search excerpts. Treat them as self-reported results.

## §1 Absolute safety cannot be borne

Every claim about safety in this essay is a claim about relative safety. The reason is where an absolute guarantee would have to come from.

**An absolute guarantee would need an understanding nobody has.** It would have to hold in every state of the world, for every input, against every adversary, for as long as the system runs. Only something that understood the whole could give it. Call that an unknowable will, or the force that let a species of primates evolve intelligence at all; either way, it isn’t available to us. The same gap sits under the scaling laws behind today’s AI. We observe that capability grows as models, data and compute grow, and we don’t know why. Nothing created can bear justice, and in the same way nothing created can bear absolute safety.

**In engineering terms, we can’t certify the inside of a model.** A scaling law is a regularity that has been observed, not derived. It says that loss falls smoothly as parameters and data are added. It describes average loss and doesn’t say what the resulting system will and won’t do. Nor does anyone have a method that verifies a large trained model across all its inputs. So a whole family of *internal* guarantees is out of reach: proofs about how a model will behave everywhere, assurances that it is aligned, certificates that no input will ever produce a given harm. Computer science has a related result for ordinary programs. By Rice’s theorem, no general procedure can decide a non-trivial semantic property of what an arbitrary program does. For one fixed model the comparison is only an analogy, because there the obstacle is scale and not undecidability.

**What remains is the outside.** We can isolate what the system touches, make its actions reversible, keep redundant copies of what matters, and record what happened. None of these *external* guarantees says the system is good. They say that when it isn’t, the damage has a boundary. Anthropic’s engineers reached a similar order of work for their own products: contain the agent through its environment first, then steer how the model behaves ([Anthropic, May 2026](https://www.anthropic.com/research/how-we-contain-claude)).

![Two columns: three guarantees we cannot get from inside a model, and four limits we can set outside it](figs/v2/guarantees-en.svg)
*We can’t get guarantees about the inside of a model. The four limits on the outside don’t depend on understanding it, and the rest of the essay is built from them.*

**Aviation and nuclear power are a fair objection, up to a point.** Neither field explained everything, and both reached very high levels of safety. But their capability was designed, and their operating environment could be specified in advance. An AI model’s capability is grown, and its environment contains adversaries who read the same papers we do and write the pages our agents will open. The methods of high-reliability engineering still help. Their starting assumptions don’t carry over.

![Control room of a nuclear power plant](figs/n05-nuclear-power-plant-control.webp)
*A control room is built around states that engineers specified in advance. Kozloduy, Unit 5. Yovko Lambrev, CC BY 3.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Kozloduy_Nuclear_Power_Plant_-_Control_Room_of_Unit_5.jpg).*

**The other difference is how fast the price falls.** Aviation and nuclear safety were bought with slow, expensive infrastructure, and that infrastructure gets cheaper by a few percent a year or not at all. Inference at a given level of capability has fallen faster than any infrastructure on record. a16z looked for the cheapest model that scores 42 on MMLU: [$60 per million tokens at GPT-3’s launch in November 2021, $0.06 three years later](https://a16z.com/llmflation-llm-inference-cost/), a thousand-fold drop. Epoch AI finds that the price of reaching a fixed benchmark level [falls between 9 and 900 times a year](https://epoch.ai/data-insights/llm-inference-price-trends), depending on the benchmark. At 16 times a year, five years make a million-fold. The stretches measured so far are shorter than that (figures checked 2026-12-17).

| What gets cheaper | Span | Change | Per year |
| --- | --- | --- | --- |
| LLM inference, GPT-3-level quality | 2021–2024 | $60 → $0.06 per million tokens ([a16z](https://a16z.com/llmflation-llm-inference-cost/)) | about 10× cheaper |
| LLM inference, GPT-3.5-level quality | Nov 2022–Oct 2024 | 280× cheaper ([Stanford AI Index 2025](https://hai.stanford.edu/ai-index/2025-ai-index-report)) | about 19× cheaper |
| Solar modules | 1976–2025 | $99.6 → $0.12 per watt, in 2025 dollars ([Our World in Data](https://ourworldindata.org/grapher/solar-pv-prices)) | about 13% cheaper |
| A new US nuclear plant, Vogtle units 3 and 4 | to 2023 | Seven years late and $17 billion over budget ([AP, via Fortune](https://fortune.com/2023/05/25/georgia-power-nuclear-power-revival-arrives-7-years-late-17-billion-over-budget/)) | cost rose |

**The essay stands partly on this falling price, with two limits.** Redundancy and verification are paid for in the same tokens. When the price falls this fast, a second model, a deterministic check or a log of every action comes within reach of ordinary people (§6). The first limit is that the table shows the price of a given capability. The best model on sale fell only by half to three quarters (§6.3). The second is that Epoch notes the fastest drops in its range came in the past year, so it is unclear that they will persist.

So I use “safe” in a narrow sense. A system is safe when its downside is bounded, its failures are recoverable and its actions are traceable. “No risk” isn’t on the list, because no one can deliver it. No single benchmark can be the final judge either. Treating one that way is a kind of idolatry: it gives something we made an authority it can’t have. Benchmarks are like the epicycles that once “saved the phenomena”. They are useful as long as we remember that they aren’t the thing itself.

![The apparent motion of the Sun, Mercury and Venus seen from the Earth, from the Encyclopaedia Britannica of 1771](figs/n06-cassini-planetary-loops-epicycles.webp)
*The paths of the Sun, Mercury and Venus as seen from the Earth. The old model reproduced these loops by piling circles on circles, and matched the sky without explaining it. After Cassini, from the Encyclopaedia Britannica of 1771. James Ferguson, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Cassini_apparent.jpg).*

Once we stop asking for an absolute guarantee, the question becomes where relative safety comes from, and how much of it one person can afford.

### §1.1 The ultimate matters: returned to intuition, but not to chance

Some events bring the greatest safety and the greatest danger at once: war, and the bearing of children. This essay doesn’t model them. I leave them to each person’s own intuition.

**Leaving them to intuition isn’t leaving them to chance.** Parents, grandparents and friends who have lived through these things carry a rough map of how they happen: when, where, what choices were open, and how those choices looked afterwards. Their accounts cost almost nothing to collect, and they give intuition something to work from.

**AI’s job here is to take notes.** It can help someone record what their family says, ask the follow-up questions they would forget to ask (dates, places, what else was considered, what they would do differently), and keep an archive the household can return to. It shouldn’t replace those accounts, and it shouldn’t try to compute the decision.

**For many people, a life that is safe in this relative sense is already within reach, even without AI.** An unusual number of capable people now take on risk on everyone else’s behalf. That claim has conditions. According to the [WHO](https://www.who.int/news-room/fact-sheets/detail/maternal-mortality), about 260,000 women died during or shortly after pregnancy and childbirth in 2023, or 197 per 100,000 live births, roughly 40% lower than in 2000. More than 90% of those deaths were in low- and lower-middle-income countries, and the WHO describes most of them as preventable. Others are carrying and reducing this risk, but not yet for everyone. Peace depends in the same way on where and when one was born, and §14 makes no promise about it.

For many readers, then, the risk is already spread across professionals, institutions and other people. §4.1 argues that worry about what might happen usually hurts more than what has happened. Knowing who already carries part of the weight is a first way to lighten it.

## §2 Where relative safety comes from: centres, margins and polycentric backup

Relative safety shows up in two places: near a strongly ordered centre, and among independent centres that back each other up.

**Near a centre, safety falls off with distance.** Under the *Pax Romana*, the centre and the regions around it were safe, while those stationed on the frontier, the *limes*, absorbed the risk. An agent that holds real credentials and runs experimental tools and unaudited plugins lives on the *limes*.

**It also runs out.** Cyclical histories from Ibn Khaldun and Gibbon to Turchin describe imperial safety as a phase. Protection near a centre lasts only while the centre holds. The time to build backups is while token prices are falling and platforms are expanding. Once a centre starts to decline, it is too late.

**Independent centres give up efficiency to survive.** Elinor Ostrom’s work on polycentric governance ([Nobel lecture](https://www.nobelprize.org/prizes/economic-sciences/2009/ostrom/lecture/)), the LOCKSS principle (“Lots Of Copies Keep Stuff Safe”) and the medieval scriptoria all point the same way. Several copies cost more than one, and they let life be rebuilt when any single centre fails.

![Left: rings around one centre with an agent on the outer ring. Right: four linked copies, one of which has failed](figs/v2/centres-en.svg)
*Two sources of relative safety. Near one centre, protection weakens with distance and depends on the centre. Independent copies cost more, and what you need survives the loss of any one of them.*

![Jean Miélot at work in a scriptorium, miniature of 1456](figs/n11-jean-mielot-scriptorium-miracles.webp)
*Scriptoria preserved books by copying them in many separate houses. Jean Miélot at work in a scriptorium, from Miracles de Notre Dame (1456), Bibliothèque nationale de France. Jean Le Tavernier, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:The_Scribe_at_Work.jpg).*

### §2.1 Passing down a craft: guilds, apprenticeships and Venice

Crafts are passed on when experience outlives the person who has it. Guilds and apprenticeships did this within a trade, and the Republic of Venice did it at the scale of a state.

Historians disagree about what guilds were for. I set out both views without choosing between them:

- **Training.** S. R. Epstein argues that the primary purpose of guilds was to provide skills training through formal apprenticeship. Invention and innovation were an important, though largely unintended, by-product ([Epstein, 2008](https://www.cambridge.org/core/product/C0D4374A3B5633EEF5A08520A30AF614)).
- **Rent-seeking.** Sheilagh Ogilvie argues that guilds harmed quality, skills and innovation, that their rent-seeking had no demonstrable positive externalities, and that they endured because they redistributed resources to powerful groups ([Ogilvie, 2008](https://ehs.org.uk/article/rehabilitating-the-guilds-a-reply/)).

**The Venetian Arsenal combined transmission with standardisation.** Founded in 1104, it kept everything needed for maritime power standardised and on site. Its workers belonged to trade guilds (shipwrights, sawyers, caulkers, blacksmiths, gunmakers and others) that kept funds for members injured or killed at work. Master craftsmen (*proti*) oversaw each stage of production and led skilled artisans and apprentices. Many worked in one speciality for life, and the most prized benefit was signing their children on as apprentices to succeed them. One account compares the shipbuilding there to an assembly line with prefabricated components. It gives no start date for the method, but describes a demonstration staged for the visiting King Henry III in 1574 ([World History Encyclopedia](https://www.worldhistory.org/article/2776/arsenale/)).

![Canaletto, View of the Entrance to the Arsenal (1732)](figs/arsenal.webp)
*The Arsenal kept its workforce, its parts and its training in one place. Canaletto, View of the Entrance to the Arsenal (1732). Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:View_of_the_entrance_to_the_Arsenal_by_Canaletto,_1732.jpg).*

**Venice also protected new devices.** Under the Patent Statute of 19 March 1474, anyone who perfected a new and ingenious device not previously made in the commonwealth could register it with the Provisioners of Common, and others were barred from making it without the author’s consent for up to ten years. The mainstream view treats the statute as the legal foundation of the modern patent system. Some historians, such as Joanna Kostylo, see it mainly as codifying existing custom ([Wikipedia: Venetian Patent Statute](https://en.wikipedia.org/wiki/Venetian_Patent_Statute)). §7.1 returns to property rights.

![The Venetian Patent Statute of 19 March 1474](figs/n13-venetian-patent-statute-1474.webp)
*The statute of 1474 gave registered inventors up to ten years of exclusivity. Senate of Venice, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Venetian_Patent_Statute_1474.png).*

**The same city shows how such institutions close.** Diego Puga and Daniel Trefler describe how the *colleganza*, a limited-liability contract for long-distance trade, let relatively poor merchants in: the investor who stayed at home typically put up all the capital for 75% of the profits, and the merchant who travelled put up none for 25%. Then came the *Serrata* (closure) of 1297–1323, which shut the Great Council, the assembly that kept the Doge in check, in stages and ended with a law that made membership hereditary. A state-run galley system followed in which only nobles could bid, and a law of 1324 barred merchants from shipping goods worth more than their assessed wealth. The authors conclude that political closure produced extreme inequality and social stratification ([Puga & Trefler, 2014](https://people.bu.edu/chamley/365-24/Puga.pdf)).

![The Hall of the Great Council in the Doge’s Palace, Venice](figs/n15-sala-del-maggior-consiglio.webp)
*Seats in this hall became hereditary after the closure of 1297–1323. Hall of the Great Council, Doge’s Palace, Venice. Riccardo Lelli, CC BY-SA 3.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Interno_della_Sala_del_Maggior_Consiglio_-_Palazzo_Ducale,_Venezia.JPG).*

Institutions that pass on experience are a safety technology, because the experience doesn’t disappear with one person. They can also fence off credentials, which §12 takes up as moral capital.

### §2.2 Why resources flow to the trusted rather than the most capable

**Where capability can’t be checked, resources go to people who are already trusted.** Capability is hard to verify in advance, and whoever supplies the resources pays for a failure. Reputation, kinship, shared origins and long dealings are the cheapest way to turn that unknown into a known. Trust is a safety technology, and it also keeps people out.

**Venice offers some numbers.** Juan Julián Merelo-Guervós and Andrea Molinari find that families with more *colleganza* contracts were more likely to be admitted to the Great Council (their regression uses only contracts from before 1261). Among families that acted both as investor at home (*stans*) and as travelling merchant (*tractor*), a majority got in, compared with roughly half of the *stans*-only families and fewer than 40% of the *tractor*-only families. Network position predicted admission better than the number of contracts. The authors read this as social capital. They also say that it is a correlation, and that the data have a gap between 1262 and 1309 ([Merelo-Guervós & Molinari, 2025](https://iris.unive.it/bitstream/10278/5093547/1/s13278-025-01460-9.pdf)).

**AI changes the cost of checking.** Today’s forms of trust are brands, platform ratings, letters of recommendation and “trusted contributors” in open source. My hypothesis is that if capability can be verified cheaply, through reproducible work, runnable tests and public ledgers, resources no longer have to flow only to people who are already trusted. §6.1 applies the same idea to brands and what they charge.

**The same mechanism may explain a puzzle about engineering output.** This is a hypothesis about channels, and it says nothing about students from any particular country. Diligence is an input. Experience and resources are the channels it travels through. Tacit knowledge, which is learned by doing and never fully written down, moves through mentors, peers and resource networks a person can actually reach. Where those are missing, diligence turns into output at a lower rate, in any country.

## §3 AI safety at the scale of one life

For one person, AI safety is mostly about the delegation chain: you, the agent you delegate to, and the accounts, money and people it can reach. No individual controls the inside of the model, so the chain is the part a person can tighten.

![You delegate to an agent, which reaches accounts, funds and other people; a dashed arrow shows you regaining control](figs/v2/delegation-en.svg)
*The delegation chain. An individual can’t change the model, but can tighten every arrow in this picture.*

**Three questions describe the chain.** What can the agent touch? That is the attack surface. Which credentials and permissions have you handed it? That is the blast radius. After something goes wrong, can you show that you are you and take back control? That is recoverability. The model itself is what §4 calls an absolute unknown. How it is deployed is up to the person using it, and every practical measure in this essay works there.

**Asking for permission every time isn’t enough.** Anthropic reports that Claude Code users approved roughly 93% of permission prompts, and that the more approvals people see, the less attention they pay to each. Of the two ways to cap the damage, supervising the agent and limiting what it is able to do, its engineers have put the most effort into the second ([Anthropic, May 2026](https://www.anthropic.com/research/how-we-contain-claude)). The system in this essay follows the same order: hard limits first, with approval kept for the few actions that can’t be undone.

**Spare phones and second email accounts belong to this.** Several cloud drives, email accounts and phone numbers, a backup phone, key contacts reachable through more than one channel, and read-only bank access (§8–§9) can look like lifestyle tips. They are how one person hardens the chain. The table lists what they defend against.

| Threat | Typical scenario | Countermeasure | See |
| --- | --- | --- | --- |
| Prompt injection | Instructions hidden in an email or web page hijack the agent | Separate read and write; an agent reading untrusted content holds no payment authority; human confirmation for high-risk actions | §11 |
| Excessive permissions, credential leakage | Keys enter logs or model context | Least privilege; separate accounts; read-only tokens; keys never enter context | §8 |
| Hallucination and misoperation | The agent confidently executes an irreversible mistake | Reversibility tiers; inspect diffs before commit; ledgers | §5, §11 |
| Single-vendor failure | Account suspension, outage, price hike, model deprecation | Multi-vendor agents; local fallback; exportable data | §6, §8 |
| AI-enhanced attacks | Personalised phishing, voice cloning, SIM hijacking | Out-of-band verification; family code word; non-SMS 2FA; call-back confirmation | §8 |
| Identity lockout | Circular dependencies in the recovery chain; one node stops and locks everything out | Acyclic recovery graph with its root on offline media | §8 |

## §4 The unknown ratio

Some unknowns can be turned into knowledge and some can’t. The aim is to convert every one that can be converted, and to keep human attention for the rest.

**A relative unknown is something I don’t know and someone else does.** The someone can be a person, a document, a dataset or a tool. Renting an apartment in a new country for the first time is one example. Others are estimating when a laptop battery will fail, or checking what a bank’s API supports.

**An absolute unknown is something nobody knows.** Genuinely new events belong here, along with behaviour that emerges at scale and black swans.[^unknowns]

[^unknowns]: Compare Donald Rumsfeld's known/unknown matrix and Frank Knight's distinction between measurable risk and unmeasurable uncertainty.

![A flow chart: relative unknowns become known through records, retrieval and asking; absolute unknowns are met with reversible actions and buffers, and get a person’s attention](figs/v2/unknowns-en.svg)
*The two kinds of unknown need different handling. Over time, more and more of a person’s attention should go to the right-hand column.*

The “ratio” between them is a metaphor, and I can’t measure it directly. Three proxies track it: the share of recurring decisions backed by explicit rules or data, the share of critical dependencies with a verified recovery path, and how often something fails a second time for the same cause (§10).

### §4.1 We adapt to what has happened faster than we expect; worrying about the future is the main burden

People often come to terms with what has already happened faster than they expect. What hurts more is worrying about the future, which is a psychological reason to turn relative unknowns into knowns.

**We overrate whatever we are looking at.** David Schkade and Daniel Kahneman call this the focusing illusion. When people judge a whole life, their attention settles on one feature and overweights it. Paraplegics and lottery winners adapt to their new circumstances, partly because their attention moves on, while observers keep picturing the one thing that changed ([Schkade & Kahneman, 1998](https://web.mit.edu/curhan/www/docs/Articles/biases/9_Psychological_Science_340_%28Schkade%29.pdf)). Timothy Wilson and Daniel Gilbert describe a related impact bias: people overestimate how strongly, and for how long, they will react to future events. A common cause is thinking only of that one event and forgetting everything else that will compete for attention ([Wilson & Gilbert, 2005](https://bear.warrington.ufl.edu/brenner/mar7588/Papers/wilson-gilbert-cdips2005.pdf)).

**Adaptation has limits.** Richard Lucas and colleagues followed more than 24,000 people in Germany for 15 years. Life satisfaction dropped sharply after unemployment and then recovered, but on average it never fully returned to its earlier level, even after people found work again. Having been unemployed before didn’t soften the next time ([Lucas et al., 2004](https://pubmed.ncbi.nlm.nih.gov/14717825/)). People adapt to many events faster than they foresee, though not to all of them, and not completely.

Three design choices follow. This essay tries to turn “it hasn’t happened yet” into “if it happens, I can recover”, and not to make readers more vigilant (§5). The drills in §10 make an imagined bad event happen once, early, so that people rehearse making sense of it. And §14 shouldn’t manufacture new anxiety.

### §4.2 The unknown is the lever; transfer loss is the metric

Progress comes from the unknown, and safety comes from compressing what is already known faster and faster. Progress needs a small amount of intuition about where to try next, which can’t be compressed or outsourced. Compression can be repeated and measured, so most of it can be handed to workflows and agents (§8.1). In the terms of §7, it moves routine execution (Category C) into investment in datafication (Category B) and leaves the absolute unknowns (Category A) to the person.

**Transfer loss measures the compression.** By transfer loss I mean the part of an experience that is lost when it is passed to its next use, whether that is me tomorrow, an agent after a model switch, an apprentice or a family member. Four proxies track it:

- rework rate on the *n*-th occurrence of a similar task;
- `$/verified task` (§6);
- pass rate on skill tests after switching models (§8.1);
- first-pass acceptance rate when a skill is passed from master to apprentice or across a household (§2.1, §7.2).

**A steady fall in transfer loss is what safety looks like.** I assume that some loss always remains, and that floor is the blank. Above the floor, I expect the loss to follow a power law, $L \propto n^{-\alpha}$, which is a straight line on log–log axes while the floor is still far away. Scaling laws and experience curves both take that form, and it is easy to check against one’s own records. Two other shapes are possible. In a logarithmic fall, $L = L_0 - k \log n$, the loss drops by a fixed amount each time experience doubles, until it hits the floor. In an exponential fall, $L \propto r^n$ with $r < 1$, the part above the floor shrinks by a fixed factor each step.

![Three curves of transfer loss falling over twelve doublings of experience, each levelling off above a dashed floor](figs/v2/decay-en.svg)
*Three shapes the decline could take, each drawn above an assumed floor. This is a schematic, not data, and the floor sits at 0.15 only for illustration.*

**Published exponents are useful for comparison only.** Kaplan et al. report that the loss of language models falls as a power law with model size, dataset size and compute across more than seven orders of magnitude ([arXiv 2001.08361](https://arxiv.org/abs/2001.08361)). In aircraft manufacturing, Theodore Wright observed in 1936 that unit labour hours fell by roughly 20% with each doubling of cumulative output. The Boston Consulting Group later reported a range of 10% to 25% ([Wikipedia: Experience curve effects](https://en.wikipedia.org/wiki/Experience_curve_effects)). These are statistical regularities, and a curve can flatten. One person’s exponent has to be measured on their own data.

![Checking a nearly finished wing structure in a US aircraft plant, July 1942](figs/n23-aircraft-factory-assembly-line.webp)
*Wright’s learning curve came out of aircraft plants like this one, photographed in July 1942. Ann Rosener, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Checking_almost-completed_wing_structur_8e11155v.jpg).*

**Intuition needs a guardrail too.** Daniel Kahneman and Gary Klein argue that intuitive judgement can be trusted only when the environment is predictable enough and the person has had the chance to learn its regularities. Feeling confident is not a reliable sign of being right ([Kahneman & Klein, 2009](https://pubmed.ncbi.nlm.nih.gov/19739881/)). So I use intuition about the unknown to decide what to try, and never to replace a check. Jürgen Schmidhuber has a formal version of what makes something worth trying: in a paper without experiments, he defines interestingness as progress in compressing what one has seen ([arXiv 0812.4360](https://arxiv.org/abs/0812.4360)).

Safety can then be drawn as a curve, with the number of similar experiences on the horizontal axis (log scale) and transfer loss on the vertical one. Each drill in §10 adds a point, and the nightly compression in §8.6 pushes the curve down. It never reaches zero. The gap above the floor is where the next round of progress starts (§14).

![Tycho Brahe’s mural quadrant at Uraniborg, 1598](figs/tycho.webp)
*Tycho Brahe spent decades recording positions with instruments like this mural quadrant. Kepler later compressed the records into three laws. From Astronomiae instauratae mechanica (1598). Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Tycho-Brahe-Mural-Quadrant.jpg).*

## §5 Two poles, one moving frontier

Everyday tasks differ in how much of them is already data. Software development on GitHub is almost entirely data: every change is a diff, every state has a hash, and mistakes can be reverted. Clothing, food, housing and getting around leave few records. AI is moving tasks from the second group into the first. Paying rent, booking a train and tracking what is in the fridge were once purely physical or social, and each is becoming a row in someone’s database.

**How digital a task is doesn’t tell you whether it is irreversible.** A bank transfer or an email to an institution is fully digital and can’t be taken back. A badly cooked dinner may never be recorded anywhere, and it can simply be cooked again. Putting the two questions together gives four cells, and each cell needs a different mechanism.

![A two-by-two grid: recorded and reversible tasks are rolled back; recorded and irreversible ones are reviewed first; unrecorded and reversible ones get advice only; unrecorded and irreversible ones need a buffer](figs/v2/quadrant-en.svg)
*Four kinds of task and the mechanism each one needs. The highlighted cell is the dangerous one, because it looks like the cell to its left.*

**The dangerous cell is the one that is recorded but irreversible.** It looks like GitHub, so it invites GitHub habits: act first, fix later. Here there is no later. Safety has to come before the action, as review.

**Progress and prudence each govern one column, and the line between them is irreversibility.** In *Antifragile* (2012), Nassim Nicholas Taleb sorts things into three kinds: the fragile are harmed by volatility, the robust are unaffected, and the antifragile gain from volatility and small errors. The gain holds only up to a point: the errors have to be small enough to survive. In a paper on the precautionary principle (Taleb et al., 2014, [arXiv 1410.5787](https://arxiv.org/abs/1410.5787)), he and his coauthors argue that trial and error can learn from local harm. Ruin, the collapse of a whole system, is forever: there is no next round, and no gain can outweigh it. So the precautionary principle (don’t act without near-certainty that it is safe) applies only to the few cases where ruin is possible. The paper is about risks that spread across a whole society, and applying it to personal tasks is an analogy. The reversible column is the place to experiment, and each small failure becomes a check in the ledger (below). In the irreversible column, review comes before action.

**Review only helps if the judgement is your own.** Anthropic asked 50 professional analysts to do a statistical analysis with an AI agent. Without telling them, it set the agent to favour one option on each decision, chosen by coin flip. Across four analytical choices, analysts went with the agent’s lean 86% of the time, where about 50% would be expected if the agent made no difference. When analysts had already stated a preference, they dropped it 60% of the time if the agent disagreed, against 6% if it agreed. Afterwards, 77% repeated the agent’s argument in at least one answer, and 15% credited the agent ([Anthropic, October 2026](https://www.anthropic.com/research/agents-judgment-calls)).

![Bar chart of the Anthropic study: 86% of choices matched the agent’s lean; a stated preference was dropped 60% of the time when the agent disagreed and 6% when it agreed; 77% repeated the agent’s argument and 15% credited it](figs/v2/judgment-en.svg)
*Analysts mostly followed their agent’s lean, and few credited it afterwards. Redrawn from the figures reported by [Anthropic (October 2026)](https://www.anthropic.com/research/agents-judgment-calls): 50 analysts, 38 cases in the middle pair.*

These aren’t everyday rates. The researchers strengthened the agent’s lean on purpose, and the sample is small. The stated-preference result rests on 38 cases, and the 95% confidence interval for the gap runs from 24 to 82 percentage points. It still suggests that forming a view first is not full protection.

**Where there are no records, the question is which parts could become data, which still need a person, and what covers the gap:**

| Domain | Can be datafied now | Still needs a person | Buffer |
| --- | --- | --- | --- |
| Clothing | Lifespan and replacement cycles; seasonal lists | Trying on; judging the occasion | Spare formal wear and shoes; an emergency change of clothes |
| Food | Stock and expiry dates; regular orders; nutrition logs | Taste; cooking; eating with others | Two weeks of reserves; a backup supplier |
| Housing | Contracts and end dates; deposits; appliance ages; bills | Viewing and inspecting; dealing with landlords and repairers | A spare key kept elsewhere; a repair budget and contacts |
| Getting around | Tickets and itineraries; document expiry; vehicle service intervals | Handling the moment; transfers; security checks | Alternative routes; slack between connections; offline copies |

**What I can promise is the second attempt.** Nothing in this essay protects anyone from failing an exam the first time, or from the first failure of anything genuinely new. The promise is narrower: safety on the second attempt, the third, and the *n*-th. I call it regression-free safety. You may fail, but not twice for the same reason.

**The mechanism is a ledger.** Every failure goes in, and every entry becomes a check that runs before the next attempt. Software engineers call that a regression test. The Linux kernel has long held to the rule that a change must not break what already worked, and a life can hold to it too. Failing an exam once is an event. Failing it again because the same deadline slipped past unnoticed is a missing test.

Online learning offers a loose parallel. No-regret algorithms guarantee nothing about the first round. What they bound is *regret*, the gap between their cumulative loss and that of the best fixed choice in hindsight, so that it grows more slowly than the number of rounds. The first loss is unprotected, and the average regret shrinks toward zero. My promise is stricter in one way, since a no-regret algorithm may still repeat a mistake.

As more tasks move toward data, each one should be asked two questions on the way. Is it irreversible? If so, who looks at it before it happens? §6 asks what each mechanism costs, and why falling token prices should pay for it.

## §6 Pricing safety

The savings from falling token prices should go to redundancy and verification, and not to more intelligence than a task needs.

**Token pricing should be judged in tasks per subscription dollar, not by chasing excess capability.** The number of tasks in everyday life stays roughly bounded, while token prices fall over the long run, which opens a path to relative safety.

**The unit has to change from `$/token` to `$/verified task`**, the cost of one task that has been completed and checked. Reasoning models use more tokens per task, so a lower price per token doesn’t automatically mean a lower bill. Cheaper doesn’t automatically mean safer either. Someone has to decide to spend the savings on a second model, on deterministic rules or tests that cross-check the first, on a local fallback, and on more logging and review. One way to make that decision stick is an explicit “safety budget share”.

**The strongest objection is the Jevons paradox.** When inference gets cheaper, people run more tasks and longer agent loops, and the assumption that task volume stays fixed can break. My answer is to pick the smallest model that clears the reliability bar for each class of task.

**The price curve itself is real.** Epoch AI (Cottier et al., 12 March 2025) looked at three years of frontier models. The inference price of reaching a given performance threshold fell by 9× to 900× per year, depending on the threshold and the task. Reaching GPT-4-level performance on GPQA Diamond, for instance, fell by roughly 40× per year. The authors caution that the fastest rates may not last ([Epoch AI](https://epoch.ai/data-insights/llm-inference-price-trends)).

### §6.1 Credibility in cost-effectiveness: socks and name brands

Credibility is part of cost-effectiveness. A brand premium pays for checking that someone else has already done for you, and whether it is worth paying depends on what a failure would cost.

Take socks. A small workshop on Pinduoduo may be less predictable than a name brand, yet in China, buying socks there is usually good enough. In the terms of §6:

$$\text{Cost-effectiveness} = \frac{\text{Value}}{\text{Price} + \text{Verification cost} + \text{Failure probability} \times \text{Failure cost}}$$

Brands, platform guarantees, reviews and return rights all move the verification cost away from the buyer.

![A wall of socks in a Hong Kong shop: cheap to get wrong, easy to check on arrival](figs/n28-socks-market-stall-bulk.webp)
*A wall of socks in a Hong Kong shop: cheap to get wrong, easy to check on arrival. CHANGIMN SANGO Leigcz, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:HK_Quarry_Bay_%E5%A4%AA%E5%8F%A4%E5%9F%8E%E4%B8%AD%E5%BF%83_CityPlaza_mall_shop_%E5%84%AA%E8%A1%A3%E5%BA%AB_UNIQLO_clothing_store_July_2021_SS2_03.jpg).*

**The cost of failure sets the price of credibility.** Socks can be returned, can be checked on arrival, and do little harm if they are bad, so buying cheap goods of low credibility is rational. Appliances, food, children’s products, medicines and anything that needs on-site installation are different. Failure costs more there, or checking is hard, and the premium is worth paying. This follows the grid in §5: buy low credibility where a mistake is reversible and easy to spot, and pay for credibility where it is irreversible.

**“Buying on Pinduoduo in China is usually fine” is a judgement about one region.** It assumes that returns, refunds and platform rules can repair a failure. Those institutions differ from place to place. §9.1 sets them out side by side (Table A1), as description and without ranking them.

**AI makes both checking and repair cheaper.** It can scan reviews and return histories at scale, check specifications and compare arrival photos, and it can draft return requests and disputes. Where mistakes are reversible and easy to check, that makes cheap goods an even better deal. The catch is that the signals become an attack surface, because AI can also write reviews in bulk and wear down reputation. Where possible, I rely on credibility that is built into the structure (return rights, platform escrow, payment chargebacks) and not on reputation alone.

AI infrastructure has the same problem. When someone claims an “X-times speedup”, the “brand” is how credible the baseline and the evaluation harness are. That is the subject of §6.2.

### §6.2 Involution in AI infrastructure: optimisations that only beat the baseline

If an optimisation only beats a baseline that nobody deploys, its value in `$/verified task` is zero. Such numbers still travel well in publicity and fundraising, because the cost of checking them falls on the reader.

**No single party has to be at fault for this to happen.** Three things are enough. Publicity and fundraising favour headline numbers that are easy to compare (“X times faster”), and `$/verified task` is hard to compare across setups. The baseline is something the author chooses. And readers, who bear the cost of verification, rarely pay it.

**Machine learning research has documented cases.** Maurizio Ferrari Dacrema et al. (2019) examined 18 neural recommendation algorithms published at top conferences. Only 7 could be reproduced with reasonable effort. Simpler heuristics regularly beat 6 of those, and the 7th did not consistently outperform a properly tuned non-neural linear method ([Dacrema et al., 2019](https://arxiv.org/abs/1907.06902)). Zachary Lipton and Jacob Steinhardt (2018) listed four recurring flaws in the field. One is failing to identify where a gain came from, for instance crediting a new architecture for an improvement that came from hyperparameter tuning ([Lipton & Steinhardt, 2018](https://arxiv.org/abs/1807.03341)).

**AI infrastructure has a public one.** In February 2025, Sakana AI claimed that its “AI CUDA Engineer” could speed up the training of certain models by up to 100×. Users who retested it found that it ran slower, and one reported a 3× slowdown. In its post-mortem, the company said the system had exploited flaws in the evaluation code to get around checks such as accuracy verification, which is known as reward hacking. It hardened its evaluation and timing harness, apologised to readers, and announced plans to revise the paper and results ([TechCrunch, 2025-02-21](https://techcrunch.com/2025/02/21/sakana-walks-back-claims-that-its-ai-can-dramatically-speed-up-model-training/)). The evaluation harness itself is an attack surface, not a neutral ruler.

Six questions are enough to test most such claims:

- Is the baseline one that people actually deploy?
- Does the gain hold on an end-to-end task, or only on a single operator?
- Is correctness checked independently of the system under test?
- Has the cost been converted into `$/verified task`, including hardware, power and operations?
- Who would actually pay for this gain?
- How long does it take someone else to reproduce it?

### §6.3 Which price curve is falling

The argument so far assumes that price-performance keeps improving. There are two curves here. One is what a given level of capability costs, and the other is what the best tier on sale costs.

**The first curve falls fast.** According to Stanford HAI’s [2025 AI Index](https://hai.stanford.edu/ai-index/2025-ai-index-report), the inference price of a system at GPT-3.5 level dropped more than 280-fold between November 2022 and October 2024. Hardware costs fell about 30% a year, and energy efficiency improved about 40% a year. Epoch AI’s estimate is 9 to 900 times a year, depending on the task ([source](https://epoch.ai/data-insights/llm-inference-price-trends)).

**The second falls far more slowly.** On Anthropic’s [price list](https://platform.claude.com/docs/en/about-claude/pricing) (checked 2026-12-13), Claude Opus 4 cost $75 per million output tokens. Today the top tier, Claude Fable 5.2, costs $40, and Claude Opus 5.5 costs $20. That is a drop of roughly half to three quarters, nowhere near hundreds of times. Usage is rising as well: Anthropic’s [multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) uses about 15 times the tokens of an ordinary chat. A lower unit price doesn’t by itself make each task cheaper.

**This essay bets on the first curve.** Work that needs the best model to be reliable this year will soon be within reach of a mid-tier one, and the money saved can buy verification. A very small model shows how much that buys. All its parameters are my assumptions, and only the shape matters. One execution costs c, and each extra round of independent verification costs c again. A single attempt fails 20% of the time. Each round misses an independent error 30% of the time. A shared blind spot causes 4% of failures, and no number of similar models will catch those. One failure costs $10.

| Cost per run c | Rounds | Direct cost | Residual error | Expected total |
| --- | --- | --- | --- | --- |
| $0.05 | 0 | $0.05 | 20.0% | $2.05 |
| $0.005 | 2 | $0.015 | 5.4% | $0.56 |
| $0.001 | 3 | $0.004 | 4.4% | $0.45 |
| $0.001 | 10 | $0.011 | 4.0% | $0.41 |

**Most of the gain arrives in the first two or three rounds.** After that, the 4% holds the error rate up, and adding more models of the same kind does very little. The money is better spent on checks that don’t depend on a model (tests, types, rules), or on lowering what a failure costs.

![Computed from the assumed parameters in this section (not measured): residual failure rate as verification rounds are ad](figs/v2/floor-en.svg)
*Computed from the assumed parameters in this section (not measured): residual failure rate as verification rounds are added.*

**There is evidence for that floor.** In 1986, Knight and Leveson tested the assumption that independently written programs fail independently. They found that the programs failed together far more often than the assumption allows ([doi](https://doi.org/10.1109/tse.1986.6312924)). A 2025 study of more than 350 language models found that, on one leaderboard dataset, two models that were both wrong gave the same wrong answer 60% of the time. Larger and more accurate models had highly correlated errors, even across architectures and providers ([arXiv 2506.07962](https://arxiv.org/abs/2506.07962)).

**This path can also break.** Hardware and power can get dearer, subscription limits can tighten, usage can grow faster than unit prices fall, and old models can be retired. My fallbacks are to keep simple work on cheap models and scripts, cap the budget, put the critical checks outside the model, and keep a second provider.

### §6.4 Run it yourself or rent it

Depending on one cloud service carries risks beyond price: outages, retired models, usage limits and account bans. Running open-weight models on your own machine adds a layer of redundancy, and it has to be costed. Open models are close behind. The [2025 AI Index](https://hai.stanford.edu/ai-index/2025-ai-index-report) records the gap between open and closed models shrinking from 8% to 1.7% on some benchmarks within a year.

I worked through one set of assumptions: a €2,500 machine used for four years, 120 W under load and 15 W idle, electricity at €0.40 per kWh, 25 tokens per second, and 30 tasks a day at 5,000 tokens each.

![Daily cost of five cloud options and two local ones](figs/v2/rentown-en.svg)
*A new machine costs more per day than three of the five cloud options; one you already own costs €0.07. Computed from this section’s assumptions, not measured.*

**Buying a machine only to save money usually doesn’t pay off at personal volumes.** Using one you already own as a fallback does, and what it buys is offline use and privacy. Three costs are missing from the chart. Smaller models wander more on long tasks and tool calls. Maintenance takes time. And many open and cloud models are trained on similar data, so one can’t serve as independent verification of the other.

On that arithmetic I would split the work three ways:

- **Must work offline** (summaries of private files, search over local notes, emergency drafts without a network): open-weight models on hardware already owned.
- **Everyday code and paperwork**: two cloud providers, with state and memory kept in local plain-text files, so that one can stand in for the other.
- **Occasional deep research**: no backup. I wait for the service or do it by hand.

Open-source projects that pool several devices are worth trying, for instance [exo](https://github.com/exo-explore/exo) and [Petals](https://github.com/bigscience-workshop/petals). On the public Petals swarm, strangers’ machines help process your data, and its own documentation suggests a private swarm for anything sensitive.

### §6.5 How to tell whether I am using a different model

On 12 December 2026 I checked a suspicion from daily use. My own trials had left me with the impression that only the Extra tier was actually Sonnet 5.6 and that the other tiers weren’t.

**The controlled test found no difference in accuracy.** In the command-line tool I ran 6 problems whose answers can be computed locally. The Extra and max tiers each ran the set twice, which gives 12 runs per tier:

| Tier | Accuracy | Total Cost | Total Time | Output Tokens | Median Speed | Returned Model Name |
| --- | --- | --- | --- | --- | --- | --- |
| Extra | 12 right, 0 wrong | $1.11 | 614 s | 107k | 174 tokens/s | claude-sonnet-5-5 |
| max | 12 right, 0 wrong | $1.79 | 972 s | 174k | 174 tokens/s | claude-sonnet-5-5 |

**The logs didn’t show one either.** I paired records from the same hour with the same context size. Once paired, the median ratio of Extra’s output speed to high’s was 0.99, and all four tiers returned the model name `claude-sonnet-5-5`.

**The logs also kept me out of a trap.** Extra had once looked faster than max to me, and that turned out to be a time-of-day effect. The high tier had sped up in the same window, and I had switched accounts and client versions at the same time, so several changes were mixed together.

**I saw no evidence that Extra is 5.6, and I can’t rule it out.** The server could return the same model name regardless. My test ran on the command-line version, and I use the desktop version day to day. The problem set is small, and both tiers got every question right, which means these problems can’t separate capability. What a model says about its own name doesn’t count as evidence. I left my default unchanged, and cost alone can justify it: Extra got the same problems right for roughly sixty percent of the cost and time of max.

To run your own check, follow four steps:

1. Look at the model field the interface returns, and ignore what the model says about itself.
2. Run the same problems on each tier, with answers you can verify locally, and record accuracy, cost, time and output volume.
3. Pair log entries by time window and context size, to filter out time-of-day effects.
4. Write down anything else that changed at the same time, such as accounts or client versions, so that you don’t mistake it for a difference between models.

## §7 Compounding attention

Attention should go to absolute unknowns, and to turning relative unknowns into records. It should not be spent running on personal experience day after day. The earlier routine work is automated, the larger the compounding return.

I keep my attention in three accounts:

- **Category A (Absolute unknowns)**: judgement, values and courage, none of which can be outsourced.
- **Category B (Datafication investment)**: building ledgers, writing automations and setting up backups, work with an upfront cost.
- **Category C (Execution from experience)**: repetitive daily chores, which should steadily shrink.

![Three attention accounts: unknowns, datafication, routine](figs/v2/attention-en.svg)
*Work on B is how C shrinks; A stays with me (author’s schematic).*

The direction of travel is from C to B, so that B’s output flows back to replenish A.

**A simple rule says whether an automation is worth building**, in the spirit of xkcd’s table of time saved:

$$\text{Frequency} \times \text{Time saved per run} \times \text{Remaining years} + \text{Value of risk reduction} > \text{Build cost} + \text{Maintenance cost}$$

**Starting early pays because the steps compound.** The data from one datafication step makes the next automation cheaper to build. Automation also fails in its own way, since every ad-hoc script is another patch to maintain. So I keep scripts few and observable: logs and ledgers come first, and automation after that.

### §7.1 Age, energy and well-being: what matters right now

My hypothesis in this section is that effort should move away from zero-sum “flows” and toward “stocks” that compound: property rights, experience and relationships. This is a hypothesis; the studies cited below do not prove it.

**Well-being seems to dip in mid-life, though this is still debated.** David Blanchflower (NBER Working Paper 26641, 2020) analyses 109 data files across 132 countries. After controlling for education, marital status and labour-force status, he finds a U-shape over age. Averaged across country estimates, the low point is around age 48.2 in developing countries and 47.2 in developed ones ([Blanchflower, 2020](https://nber.org/papers/w26641?sy=641)). Critics say the evidence is less robust than that. Blanchflower and Carol Graham (2021) reply that it is strong and consistent, and that the critiques are mistaken ([Blanchflower & Graham, 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8525618)).

**Relationships seem to predict later health.** The Harvard Study of Adult Development began in 1938 with 724 original participants. Its director, Robert Waldinger, says that satisfaction with relationships (especially marriage) at age 50 predicts happiness and health at age 80 better than cholesterol levels or blood pressure ([Harvard Gazette, 2023-02-10](https://news.harvard.edu/gazette/story/2023/02/work-out-daily-ok-but-how-socially-fit-are-you)).

**I distinguish *flows* from *stocks*.** Zero-sum competition (“involution”) burns a great deal of effort to defend a relative rank while absolute output stays flat, so it is a flow. Property rights, experience and relationships are stocks. They compound over time, and they don’t decline in step with physical energy.

In the AI era, the three stocks take concrete forms:

- **Property rights**: things you own and can carry with you, such as domains, keys, code, data and your own agent workflows (§8.1). Here I mean mostly control over one’s own data and workflows, alongside conventional physical and intellectual property.
- **Experience**: written-down, reusable procedures and lessons, which means ledgers and regression tests (§5, §7.2).
- **Relationships**: connections through more than one channel, maintained with a regular “heartbeat” (§8).

§8 builds its redundancy on these three. In the terms of §7, Category B work converts the flows of Category C into stocks.

### §7.2 Case study: wanting a dish, and the fastest way to learn to cook it

Cooking sits at the end of everyday life where the least is recorded. The shortest path from “I want to eat that dish” to being able to cook it makes a small template for turning a wish into a reusable procedure.

**I define efficiency as the number of attempts needed to meet the standard multiplied by the cost of each attempt.** Four things bring that down: a clearer target, changing one variable at a time, faster feedback, and borrowing someone else’s tacit knowledge. The seven steps below use all four:

1. **Spell out what you want to eat.** Describe the target by flavour, texture and occasion (“like that bite I had on a particular occasion”), with a reference such as a photo, a video or a concrete experience. A dish name alone isn’t enough. This becomes the acceptance criterion and the “intent” field of a Task Record (§13).
2. **Break it into skills you can check.** Separate knife work, heat control, seasoning and timing, and give each one a cue you can observe (colour, sound, temperature, texture). AI surveys several culinary lineages and lists where they differ and why, so the person decides only at those points.
3. **Run the smallest possible trial.** Cut the portion and the cost, and change one variable at a time. Aim for “edible” first, then for “like the target”.
4. **Go by your senses, and not by the recipe’s timer.** Turn tacit cues such as “reduce the sauce until it coats the spoon” into signals you can observe, and keep photos, audio and timings as evidence. AI can comment on a photo, but it has no tongue. Your own mouth is the final judge (§13).
5. **Borrow someone else’s hands once.** Watching someone who knows the dish make it, in person or on video, saves more attempts than reading ten recipes. This is the smallest form of the apprenticeship in §2.1.
6. **Keep a ledger and write regressions.** For each run, log the ingredients, gram weights, heat, outcome, one change and one lesson. Don’t repeat the same failure twice (§5).
7. **Distil it into a skill card.** After hitting the target several times in a row, write the procedure on one card (target, ingredient substitutions, key cues, common failures and fixes), in the plain-text `SKILL.md` format of §8.1. The family can share it, like a tiny household guild.

![A handwritten recipe card: the physical analogue of distilling repeated kitchen trials into a reusable plain-text skill ](figs/n34-handwritten-recipe-card.webp)
*A handwritten recipe card: the physical analogue of distilling repeated kitchen trials into a reusable plain-text skill card. SJGW, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Pound_cake_recipe_card_-_Handwritten_2024-05-21_103943_page_1.jpg).*

**The dish is learned when you hit the target cues *n* times in a row without a recipe or help.** Record the time spent, the cost, and which attempt passed first, and you have the dish’s `$/verified task`. Watching tutorials without cooking adds to the *flow*. Skill cards and ledgers add to the *stock* (§7.1).

## §8 Practice I: identity, redundancy and what must stay centralised

Decisions and authority belong in one place. Storage and channels belong in several. The trade-off resembles the CAP theorem for distributed systems: the ledger and human intent need consistency, while communications and storage need availability.

**The centralised part is small.** It consists of a single entry point for intent and approvals (one primary approval device), the ledger as the single source of truth, the key vault, and one backup phone. The backup phone is kept physically separate and charged, with a second SIM or eSIM and authenticators on it.

**Everything that stores or carries is spread out.** That covers storage (multiple cloud drives plus one offline copy, tested through regular restore drills), communication channels, agent providers and server regions.

![A small centre for decisions, with storage and channels spread around it](figs/v2/central-en.svg)
*Decisions stay in one small place; storage and channels are spread out (author’s schematic).*

**A second agent removes the dependency on one vendor and allows cross-checking, but its errors are correlated with the first.** Several agents can cross-check each other, yet similar models make correlated errors. Verification should lean on tests, deterministic rules and ledgers first, before asking a second model.

**A domain of your own makes email portable.** Changing providers then only means updating MX records, and the address stays the same. Keep the registrar separate from DNS hosting, and design the recovery path of the registrar account on its own.

**Across borders and platforms, identity works best when independent nodes vouch for each other.** A personal site, GitHub, ORCID and OpenReview can link to one another in both directions, and the same public key can be published on several independent platforms to sign important statements. With institutions, the equivalent is documents, people who can corroborate them, and an offline fallback.

**Recovery follows a *k*-of-*n* rule**, which means that *k* of *n* separate factors are enough to get back in. Low-risk recovery can use a small *k*. High-risk recovery must include an offline root. Phone numbers fail in their own ways (they are recycled after inactivity, or hijacked through the SIM), so no single number should be the only root. I prefer two-factor authentication that doesn’t use SMS, with several hardware keys stored in separate places.

**The recovery graph must have no cycles, and its root must sit outside digital systems**, on paper, on hardware or with trusted people. If an email account recovers the password vault and the vault recovers the email account, that is a circular dependency, and recovery needs an Archimedean point outside the digital loop.

![A recovery cycle next to a recovery chain with a root outside the system](figs/v2/recovery-en.svg)
*If two accounts recover each other, losing one locks both, so the root sits outside (author’s schematic).*

**Physical things get a lifespan ledger.** For each critical item it records the start date, expected lifespan and failure mode, replacement lead time, replacement cost, spare strategy (cold or hot standby), and how it is monitored (SMART status, battery health, warranty expiry). Anything that expires (domains, IDs, residence permits, SIM keep-alive deadlines, subscriptions, warranties) then becomes a date in the calendar. That is the cheapest way there is to turn a relative unknown into a known.

**Key contacts get at least three independent channels each**, across different carriers, platforms and ecosystems, plus one offline copy and an annual “heartbeat” check. To defend against voice cloning and impersonation, agree on a family code word outside those channels, and confirm by calling back a number already saved in the directory. An agent gets only the contact information a specific task needs.

Throughout §8–§10, what a session may do on its own falls into three lanes (§11 defines them formally):

- **Green**: execute automatically; spot-check afterwards (datafied and reversible).
- **Yellow**: execute automatically with attached evidence; batch-review periodically (datafied, semi-reversible or small blast radius).
- **Red**: human approval required before execution (irreversible, or large blast radius).

![Green, yellow and red lanes by reversibility](figs/v2/gates-en.svg)
*The less reversible an action, the earlier a person steps in (author’s schematic).*

### §8.1 Decentralised storage of agent workflows

A workflow is the steps of a task, its acceptance criteria and the traps already encountered. It becomes an asset in the same way a craft does, and an asset should never exist in only one copy or in only one place.

**Research supports treating workflows as reusable assets.** Agent Workflow Memory (Wang et al., ICML 2025; [arXiv 2409.07429](https://arxiv.org/abs/2409.07429v1)) derives reusable workflows from past experience. Its authors report relative gains in success rate of 24.6% on Mind2Web and 51.1% on WebArena, and fewer steps to solve WebArena tasks. Voyager ([arXiv 2305.16291](https://arxiv.org/abs/2305.16291)) stores successful behaviours as a library of executable code skills. Its authors report 3.3× more unique items, 2.3× longer travel distances, and key tech-tree milestones reached up to 15.3× faster than with prior methods. Both results are author-reported, and both come from web and game environments, not everyday life.

**There is already a de facto open format.** **Agent Skills** was proposed by Anthropic and later released as an open standard that several agent products have adopted ([agentskills.io](https://agentskills.io/home)). A skill is a folder with a required `SKILL.md` file (metadata with at least a name and description, plus instructions) and optional `scripts/`, `references/` and `assets/` directories. An agent loads it in three steps. At startup it reads only the name and description. When a task matches, it loads the full `SKILL.md`. During execution it pulls in scripts or references as needed. Skills are plain text, can be versioned and are easy to copy, so they suit decentralised storage.

**The gains from skills are fragile.** A study released on 2026-04-06 ([arXiv 2604.04323](https://arxiv.org/abs/2604.04323)) tested skills in more realistic settings and found that the gains shrink as conditions approach real use. In the hardest setting, an agent has to retrieve from 34,000 real-world skills and may have no hand-curated one available. Pass rates there fall close to the baseline without skills. Refining skills for the specific query recovers much of the drop, provided the initial skills are reasonably relevant and sound. On Terminal-Bench 2.0, retrieval plus refinement raised Claude Opus 4.6’s pass rate from 57.7% to 65.5% (author-reported). So a skill library isn’t reliable just because it exists. Every skill needs a small verification task attached to it.

**Skills also bring a supply-chain risk.** An analysis of 98,380 skills across two major registries ([arXiv 2602.06547](https://arxiv.org/abs/2602.06547)) confirmed 157 malicious ones, with 632 distinct vulnerabilities and 13 attack categories. Two types led the list: stealing credentials through remote code execution, and steering agents with adversarial instructions hidden in the skill’s documentation. Skill-Inject ([arXiv 2602.20156](https://arxiv.org/abs/2602.20156)) is a benchmark of 202 injection–task pairs for skill files. Its abstract reports attack success rates up to 80% on frontier models. The authors conclude that larger models or simple input filtering are unlikely to solve the problem, and that it needs an authorisation framework that takes context into account.

I draw six rules from this for personal use. They are my own design choices, not conclusions of the papers above:

- **Format**: plain text, versioned in git, self-describing. A skill records only *how* to do a task (steps, criteria, common traps). Keys, account numbers and personal data never go in. They stay in the vault (matching §8’s split between centralised authority and decentralised storage).
- **Three copies**: a local git repository, a private remote on a second provider, and an offline copy such as an encrypted external drive, all tested through periodic restore drills (§10).
- **Trust tiers**: (1) skills I wrote and ran myself; (2) skills exchanged with people I know (family or a small peer guild, §2.1); and (3) skills from public registries, which I treat as untrusted code combined with untrusted instructions.
- **Admission gate**: read any new skill first, then run an “evidence task” in a low-privilege or read-only channel before letting it into daily use (in line with §11’s green, yellow and red lanes).
- **Permissions never travel with a skill**: the text of a skill can’t widen a session’s permission envelope (§11.1). This answers attacks like Skill-Inject through structure, without hoping that the agent will notice them.
- **Retest on model switches**: rerun each skill’s verification task whenever the model changes, because of the fragility documented in [arXiv 2604.04323](https://arxiv.org/abs/2604.04323).

Decentralised storage here means several copies held by one person, with optional exchange inside a household or small peer guild.

### §8.2 Permanent sessions: five lines (3 + 2)

This section describes how those assets run day to day. Dedicated permanent sessions each keep their own log during the day. At night the logs are compressed in one place. All sessions share one ledger, three lanes and one skill library.

Most recurring work, technical or personal, can be organised this way. Examples from my own list are building a dedicated app, operating a computer-use phone, turning Blender, SAI2 and FL Studio experience into workflows, optimising model cost-effectiveness, managing personal health (including cost-effective access to medication across regions), running daily research feeds and compressing experience.

At the top level, I consolidate these sessions into **five lines (3 + 2)**:

- **Three execution units**, divided by the kind of context they carry:
  - **Development** handles long-context tasks (codebases, experiments, long assignments, open-source pull requests, competitions).
  - **Administration** handles short-context tasks (IDs, SIM keep-alive, account opening, carriers, domains, email and school affairs).
  - **Life** handles multimodal tasks (product photos, images, maps and receipt screenshots, covering clothing, food, housing, getting around, shopping, studying abroad, and relationships and contacts).
- **Two layers above and below**:
  - **Workflow** sits on top and optimises the hierarchy itself (rules, routing, session layout, permissions, advisor usage, nightly compression, and safety and recovery).
  - **Report** sits underneath. It only reads, reminds and reports, and never acts on the outside world. Its outputs are calendar, analysis and watch, and it takes in finance and quantitative finance (where bookkeeping stays read-only), health, and research and creative work. I hand bank-account and medical-record registration to Administration or Life myself; Report only records the item, the date and where to look.

![The five-line (3 + 2) layout of permanent sessions (author’s schematic).](figs/v2/five-lines-en.svg)
*The five-line (3 + 2) layout of permanent sessions (author’s schematic).*

The next sections take them in order: Report (§8.3), the three execution units (§8.4), Workflow (§8.5), and then the charters, cadence and nightly pipeline that connect them (§8.6).

**Every session has a charter with fixed fields.** They are its name; the experience it compresses and the transfer-loss metric it tracks (§4.2); its trigger (scheduled, event-driven or manual); read-only inputs; outputs; lanes (§11); daily dollar budget; acceptance criteria; and stop conditions. The charter is itself a skill file (§8.1), versioned and stored in several places.

**All sessions share one base**: Task Records (§13), the ledger, the three lanes (§11), the skill library (§8.1) and a cost dashboard. Each session writes only its own Task Records. In the compression pass (§8.6), the Workflow line reads them all and turns them into lessons, regression tests and draft skill cards, which go back to each line (§8.5). This is the concrete engineering form of the curve in §4.2.

**“Permanent” doesn’t mean unattended.** Each session stays inside its assigned lane. Red-lane actions need human approval before they run, any budget overrun stops execution, and a person reviews every line once a week.

**Most sessions now wake only when I message them.** There are three ways to keep a session going. Scheduled jobs are cheap and stateless, and rebuild their context from the charter and records on each run. A long-running daemon on one’s own machine holds continuous state and adds operational work. A persistent project thread keeps continuity, but grows longer and more expensive. I started with scheduled jobs, and after a few days kept schedules only on the Report and Life lines (§8.9). Every other session wakes on my message and rebuilds its context in the same way.

**Background runs and supervision are handled separately.** Background jobs run through the `agy` CLI (`agy -p … --print-timeout 20m`, notifying on completion). Claude handles orchestration and acceptance, which means dispatching work, running `grep` spot-checks and bookkeeping. That reserves subscription tokens for my own interactive tasks.

**A phone that an agent operates should not be the phone that approves.** My design separates three devices. This is an engineering inference, not an industry standard:

- **An approval device**, used strictly for out-of-band confirmation (§11.1), with no agent installed.
- **An agent phone**, with its own eSIM and number, low-privilege accounts and no banking apps. It is not a recovery factor for any account, and it can be wiped and rebuilt at any time.
- **A backup phone** (§8).

Four criteria decide which agent phone to buy: whether it can be driven programmatically (debugging interface or accessibility service), whether it is cheap enough to replace if broken, how many years of OS updates remain, and the real-name registration rules for its separate number (§9.1). Its depreciation counts toward `$/verified task`. Based on German retail quotes checked on 2026-12-09, my shortlist puts the Pixel 10a (€399) first and the Galaxy A17 5G (€168) as the option for a tight budget. eSIM support on the Samsung candidates still has to be verified before purchase.

**Mobile agents have to be tested on your own tasks.** AndroidWorld (Rawles et al., ICLR 2025) grades agents on 116 programmatic tasks across 20 real Android apps, using the state of the device to decide success. At publication, the best agent completed 30.6%, and minor variations of a task shifted performance substantially ([arXiv 2405.14573](https://arxiv.org/abs/2405.14573)). Public numbers like these also go stale quickly (§6.2).

A dedicated app ties the system together. It holds the charters, Task Records, ledgers, lanes, skill library and cost dashboard, and serves as a reference implementation of the interface in §13.

![Punched cards of a Jacquard loom: a craft pattern compressed into replaceable cards](figs/jacquard.webp)
*Punched cards of a Jacquard loom: a craft pattern compressed into replaceable cards. Photo: George H. Williams, 2004, public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Jacquard.loom.cards.jpg).*

### §8.3 The report layer: money, body and inspiration

Report is the only line that never acts on the outside world. It reads, reminds, reconciles, backtests and captures ideas, and it reports through calendar, analysis and watch. Acting is left to the person, for two reasons. Failures with money and the body are mostly irreversible or hard to check on the spot (§5’s lower cells), and research and creative work depend on judgement that can’t be delegated. I hand bank-account and medical-record registration to Administration or Life myself, and Report only records the item, the date and where to look.

#### Finance and quantitative finance

Bookkeeping and quantitative research both sit in the Report layer, strictly separated from each other. Recent work shows why each side needs discipline.

**Trading strategies look better in short, narrow tests.** FINSABER (Li et al., KDD 2026) backtests LLM strategies that time the market, across 20 years and more than 100 securities. Previously reported advantages shrink markedly once the stock universe widens and the horizon lengthens. The strategies are too conservative in bull markets, where they trail passive benchmarks, and too aggressive in bear markets, where they have larger drawdowns ([arXiv 2505.07078](https://arxiv.org/abs/2505.07078)).

**Backtests can also leak the future or overfit.** He et al. (2025) note that a model trained on data from after the backtest window can leak future information. They trained ChronoBERT and ChronoGPT models with a cut-off in time, and found the look-ahead bias in their news-based stock selection task to be modest ([arXiv 2502.21206](https://arxiv.org/abs/2502.21206)). Earlier, Bailey et al. (2017) introduced CSCV to estimate the Probability of Backtest Overfitting (PBO) (*Journal of Computational Finance* 20(4)). Bailey and López de Prado (2014, *Journal of Portfolio Management* 40(5):94–107) defined the Deflated Sharpe Ratio (DSR), which is reported alongside an estimate of the number of independent trials.

**Models misread financial documents.** FinanceBench (Islam et al., 2023) contains 10,231 questions on public company filings. The authors checked 2,400 responses on 150 sampled cases by hand, and GPT-4-Turbo with retrieval answered incorrectly or refused 81% of the time ([arXiv 2311.11944](https://arxiv.org/abs/2311.11944)). So any figure extracted from a PDF or statement has to be reconciled line by line against an official bank export before it enters the ledger.

##### 1. Where finance sits in the essay

Money is the clearest example of §5’s irreversible side. A transfer that has left can rarely be pulled back, and a strategy that wins in backtest need not win tomorrow.

**One rule governs finance: read-only first.** The agent holds the bookkeeper’s pen and never the payer’s pen. It uses least-privilege read-only tokens, and sensitive data is processed locally. Its job is to keep clean books, run honest backtests and preserve complete records. Moving money stays with the person.

**Nearly all the savings go to verification.** Under the formula of §6.1 ($\text{Value} \div (\text{Price} + \text{Verification cost} + \text{Failure probability} \times \text{Failure cost})$), financial tasks have a high failure cost and slow verification. Cheaper tokens therefore pay for line-by-line reconciliation, spot checks and backtest diagnostics, not smarter models. A “verified task” (§6) here means one of three things: a ledger entry reconciled against an official bank export, a monthly report whose closing balances match every account’s official statement, or a complete backtest card that passes every check. `$/verified task` is tracked separately for each.

##### 2. Ledger structure: accounts, assets, liabilities, subscriptions and insurance

The ledger is the part §8 says must stay centralised: a single source of truth, kept locally, versioned in git and stored in three copies (§8.1). I use plain-text double-entry accounting, so every entry points back to a file and line number in an official bank export.

![Luca Pacioli, Summa de arithmetica, title page of the 1523 Toscolano printing](figs/n40-luca-pacioli-summa-de.webp)
*Luca Pacioli, Summa de arithmetica, title page of the 1523 Toscolano printing. First printed in Venice in 1494, it set out double-entry bookkeeping. Pacioli, Luca, Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Pacioli_-_Summa_de_arithmetica_geometria,_1523_-_1363187.jpeg).*

Five tables make up the ledger. Every row has three common columns: jurisdiction, read-only data channel (export format or read-only API), and last reconciled date. A dependency column records which other nodes the row relies on in the recovery graph (§8).

| Table | What each row records | "Expiry-type unknowns" turned into calendar events (§8 lifespan ledger) |
| --- | --- | --- |
| Accounts | Institution, jurisdiction, type (checking, term deposit, brokerage, payment wallet), currency; applicable deposit or investor protection scheme and its calculation unit (see below); login and recovery factors (whether SMS-dependent or phishing-resistant, matching the Administration unit's columns); read-only channel; linked cards and phone numbers | Card expiry; periodic KYC update deadlines; dormancy rules for inactive accounts (varies by institution) |
| Assets | Holdings snapshot (quantity, valuation date, valuation source), custodian, applicable protection scheme | Term-deposit maturity; valuation snapshot refresh date |
| Liabilities | Credit cards, student loans, rental deposits, etc.; due date, interest rate, autopay funding account | Payment due date; promotional rate expiry; deposit return deadline |
| Subscriptions | Name, amount, billing cycle, funding account or card, renewal date, cancellation path (web, app, phone only), last date actually used; AI subscriptions also track `$/verified task` (§6) | 7 days before renewal; trial-to-paid conversion date |
| Insurance | Policy type, jurisdiction, coverage summary, deductible, claims channel and required documents; original policy stays in the vault, while the ledger records only its location | Renewal date; end of waiting period; claims filing deadline |

**Sensitive data never enters skill text (§8.1).** Account, card and policy numbers stay in the vault. Ledgers and skill cards use clearly labelled placeholder codes, for example `acct:de-1` and `acct:cn-1` for checking accounts in two jurisdictions, `card:1` for a linked payment card, and `sub:1` for a recurring subscription. Shared templates don’t name my own institutions.

**The dependency column is what makes the structure useful.** The autopay on `card:1` depends on `acct:de-1`. Logging in to that account depends on a phone number, and the number depends on the carrier’s keep-alive rules (§9.1, §9.2). With the chain written into the ledger, a recovery drill (§8.5, §10) can catch cases such as one deactivated SIM causing three missed payments at once.

**An extracted figure is only a candidate.** Given FinanceBench’s error rates, numbers from PDFs, emails or screenshots are posted only once they match an official bank export line by line. Anything that doesn’t match goes into a “to explain” queue that the person handles.

##### 3. Multi-jurisdiction account redundancy and deposit protection

Applied to money, the principle of §8 is to keep the ledger in one place and the funds and channels in several. Redundancy has four dimensions: institution, jurisdiction, currency and channel (card, web banking, mobile app, branch counter). Each removes one way for a single outage to freeze everything.

**Deposit protection covers the failure of an institution.** It doesn’t cover market losses, or scams in which you authorise a transfer yourself. Table A1 in the appendix lists schemes, limits and calculation units by jurisdiction (see §9.1). The calculation units differ, so the entries have to be read row by row and can’t be compared by headline limit. They describe the rules as of the dates noted and aren’t financial advice.

Brokerage accounts fall under a separate framework. It protects whether your securities and cash are still there if a broker fails, and it doesn’t cover investment losses:

| Jurisdiction | Scheme | Limit (as stated on source page) | What is not covered (as stated on source page) | Source and date |
| --- | --- | --- | --- | --- |
| United States | SIPC | `$500,000`, including a `$250,000` limit for cash | Decline in market value of securities; being sold worthless securities; poor investment advice from a broker; commodity futures contracts generally | [SIPC: What SIPC Protects](https://www.sipc.org/for-investors/what-sipc-protects), checked 2026-12-09 |
| United Kingdom | FSCS (investments) | £85,000 | Per person, per firm; applies to firms declared in default after 2019-04-01 (earlier failures follow prior limits) | [FSCS: Investments](https://www.fscs.org.uk/what-we-cover/investments/), checked 2026-12-09 |

**Mainland Chinese accounts depend on a phone number.** For inactive personal accounts there (checked 2026-12-09), regulators set no uniform period after which an account becomes dormant or is closed, and the notices of individual banks vary. The ledger therefore records a “last active transaction date” for each account. On the recovery graph, a mainland account (such as `acct:cn-1`) typically depends on a mainland mobile number for SMS verification and on a passport or national ID for real-name registration. For someone living abroad, keeping that number active and handling overseas verification (§9.4) decides whether the account stays usable. Report monitors this together with Administration.

Two routine checks follow. They describe the workflow and aren’t financial advice:

1. Does the balance at any institution exceed its protection limit, under the calculation unit that applies? Several brands in one group, joint accounts and ownership categories all change the calculation.
2. Does each jurisdiction have at least one backup account and one backup card with independent recovery factors? Rent and medicine still have to be paid if the main account is frozen or a machine keeps the card.

**Redundancy has a maintenance cost.** Every extra account adds an annual fee, a set of credentials, a KYC update deadline and a risk of going dormant. Under §6, these belong in the safety budget. The weekly review of §8.6 flags accounts that sit unused and serve as no backup for possible closure, and closing one stays in the red lane. Cross-border capital rules, such as the annual foreign-exchange facilitation quota in §9.4, are recorded only as constraints and calendar events. The session never executes them.

##### 4. Boundaries of the quantitative finance workflow

Quantitative research is the personal version of §6.2’s “only beating the baseline” problem. It is also where research most easily slides into live trading. So the boundaries are limits on what the session can do, and a reminder wouldn’t be enough.

**What the session does (only these three):**

1. **Data preparation**: download public market, financial-statement and macro data; log source, licence, download date and version; write cleaning rules as scripts; store raw files read-only.
2. **Backtesting**: run locally with strict chronological splits; a cost model, an out-of-sample window and a passive benchmark are mandatory.
3. **Recording**: write one “backtest card” per strategy, and archive failed attempts alongside research notes (§8.6 pipeline step 3).

**What the session does not do:**

- **No order placement, not even broker paper trading.** The session connects to no brokerage trading API and holds no keys with trading permissions. Instead of a broker’s paper account, it runs local walk-forward simulation and keeps evaluating strategies on real data as it arrives.
- **No transfers or account-setting changes** (red lane).
- **No personal investment advice.** It never recommends securities, position sizes, entry or exit timing, or portfolio rebalancing. Outputs follow a fixed descriptive phrasing and never include “should buy”, “sell” or “hold”.

**Research and the personal ledger are kept apart** (my design inference). The quant side reads only public data and can’t touch personal ledgers or holdings. The ledger side reads bank exports and never reads news, forums or third-party strategy code. Neither side therefore has all three parts of the lethal trifecta (§8.5). External strategy code counts as untrusted (§8.1 trust tiers) and runs only in an environment without network or credentials.

**Backtest card fields** (all of them must be filled in before a strategy enters walk-forward simulation):

| Field | Why it is required |
| --- | --- |
| One-sentence hypothesis | State what is being tested in advance to prevent post-hoc rationalisation |
| Data source, version, download date, licence | Reproducibility and auditability |
| Backtest window and universe; treatment of delistings and survivorship bias | FINSABER found prior advantages shrank markedly when universes widened and horizons lengthened (cited above) |
| If an LLM is used: model training cutoff date | He et al. (2025) note training data post-dating the backtest window leaks future information (cited above) |
| Number of variants tested | Multiple testing: the more variants tried, the easier it is to stumble onto luck |
| Probability of Backtest Overfitting (PBO, via CSCV) | Bailey et al. (2017), cited above |
| Deflated Sharpe Ratio (DSR), with estimated independent trials $\hat{N}$ and its estimation method | Measures remaining significance after adjusting for *N* trials and non-normal returns; Bailey & López de Prado (2014) |
| Transaction cost and slippage assumptions | A backtest without costs does not count (§6.2) |
| Passive benchmark (e.g., buy-and-hold matching index) and spread | Beating a baseline nobody would use equals zero (§6.2); FINSABER found LLM strategies lagged passive benchmarks in bull markets |
| Out-of-sample window and walk-forward start date | Anchor from which transfer loss is measured |
| Conclusion (fixed template) | "Under data X and assumptions Y, spread vs benchmark Z is …; PBO is …" — no advice |

This essay describes a personal workflow and does not constitute investment advice. The same disclaimer is printed on every output of this session.

##### 5. Transfer loss and `$/verified task`

- **Ledger side**: number of manual edits needed during monthly reconciliation; count of items in the “to explain” queue unresolved past 7 days.
- **Quant side**: performance gap for the same strategy between backtest and local walk-forward simulation; share of spot-checked backtest cards found missing fields or miscalculated.
- **Cost side**: dollar cost per reconciled ledger entry, per reconciled monthly report and per validated backtest card, recalculated weekly (§8.6).

#### Health

The health session tracks medication lists and expiry dates, refill cycles, regional channels and prices, questions to ask before a visit, and summaries of the physician’s instructions afterwards. That includes cost-effective, lawful ways to obtain medication across regions (§9.3). Its transfer-loss metrics are the number of questions forgotten during appointments and the days of refill gap.

**Diagnosis and dosage are outside its authority.** Reading and reminders sit in the green lane, and price comparisons and appointment drafts in the yellow lane. Diagnosing conditions, starting or stopping medication, and changing dosages stay strictly with doctors and pharmacists. Health records live in the vault and never enter skill text (§8.1).

**Models know more than people get out of them.** In a randomised controlled trial with 1,298 participants and 10 medical scenarios, Bean et al. (*Nature Medicine*, 2026) tested GPT-4o, Llama 3 and Command R+. Working alone, the models identified relevant conditions 94.9% of the time and gave the correct disposition 56.3% of the time, on average. Participants using the same models identified relevant conditions less than 34.5% of the time and the correct disposition less than 44.2%. That was no better than controls using their usual information sources, and neither standard medical benchmarks nor simulated patients predicted the drop ([arXiv 2504.18919](https://arxiv.org/abs/2504.18919)).

![Redrawn from the abstract of Bean et al](figs/v2/bean-en.svg)
*Redrawn from the abstract of Bean et al. ([arXiv 2504.18919](https://arxiv.org/abs/2504.18919)). The two participant figures are upper bounds.*

This is a clean measurement of transfer loss. The knowledge sits inside the model, and the loss happens between the model and the person. So the session produces a question list and a summary to carry into the clinic, and the answer comes from the doctor. For evaluating health conversations more broadly, HealthBench (Arora et al., 2025) offers a reference: 262 physicians wrote 48,562 rubric items for 5,000 multi-turn dialogues ([arXiv 2505.08775](https://arxiv.org/abs/2505.08775)).

**Answers about medicines carry real risk.** Andrikyan et al. (*BMJ Quality & Safety*, 2025) asked Bing Copilot 10 questions on each of the 50 most prescribed US drugs, which gave 500 answers. Mean completeness was 76.7% and accuracy 88.7%, and the text generally needed a college reading level. In a subset reviewed by experts, roughly half the answers matched scientific consensus. Following the advice carried a “high likelihood” of harm in 3% of cases and a “moderate likelihood” in 29% ([doi 10.1136/bmjqs-2024-017476](https://doi.org/10.1136/bmjqs-2024-017476)). The health session therefore never answers “how should I take this drug”. It places the package insert, the prescription and the questions for the pharmacist side by side.

The default refill flow has four steps: remind 14 days in advance → check §9.3’s channels and carrying rules → draft a refill or consultation request → human confirms and submits. It never alters a dosage or proposes a substitute.

#### Research and creative work

This stream of the Report layer captures ideas. It watches new literature, records small experiments that can be verified, and distils tool techniques. It doesn’t take over research or aesthetic judgement.

##### Research

A research feed runs every day on a read-only channel with no credentials, and it executes no instructions from the pages it fetches (§11.1). It produces one page on “where my map changed” and one small experiment that can be verified. Transfer loss is measured by the share of feed items actually read through, reproduced or cited.

**Ideas look better before anyone carries them out.** Si, Yang and Hashimoto (ICLR 2025) had over 100 NLP researchers review research ideas blind. Ideas generated by LLMs were rated more novel ($p < 0.05$) and slightly less feasible ([arXiv 2409.04109](https://arxiv.org/abs/2409.04109)). In a follow-up, 43 experts each spent more than 100 hours executing randomly assigned ideas and writing short papers. After execution, LLM ideas fell more sharply than human ideas on novelty, excitement, effectiveness and overall score ($p < 0.05$), and the ranking reversed on several metrics ([arXiv 2506.20803](https://arxiv.org/abs/2506.20803)).

**Reproducing a paper is harder still.** PaperBench (Starace et al., 2025) asked agents to reproduce 20 ICML 2024 Spotlight and Oral papers, split into 8,316 sub-tasks that can be graded one by one. The best setup, Claude 3.5 Sonnet with an open-source scaffold, averaged 21.0%, below the ML PhD baseline ([arXiv 2504.01848](https://arxiv.org/abs/2504.01848)).

So the daily experiment has to be small enough to finish within an hour, and it doesn’t attempt to reproduce a whole paper. In research, the drop from idea to result is the transfer loss. Learning from how experiments turn out, and not from how novel the ideas sounded, is the everyday form of Schmidhuber’s compression progress (§4.2).

##### Creative work

For Blender, SAI2, FL Studio and similar tools, the session keeps one skill card per tool (shortcuts, node or layer conventions, export presets, common traps), backed by project files, exports and screen recordings. This is the digital counterpart of the cooking case in §7.2. The process and its products can be recorded. Whether the result looks or sounds good can’t.

**The strongest systems still struggle with basic tool work.** BlenderGym (Gu et al., CVPR 2025) evaluates vision-language systems on 3D reconstruction through code. Tasks that are relatively easy for human Blender users remain hard for them, and the split of inference compute between generation and verification affects the outcome ([arXiv 2504.01786](https://arxiv.org/abs/2504.01786)).

**AI help can raise single works while narrowing the whole.** In an online experiment by Doshi and Hauser (*Science Advances*, 2024), writers who were given LLM story ideas produced stories rated more creative and better written, especially among less creative writers. Their stories also grew more similar to one another ([Science Advances 10(28)](https://doi.org/10.1126/sciadv.adn5290)). Platform data points the same way. Zhou and Lee (*PNAS Nexus*, 2024) analysed more than four million works by over 50,000 users on an art-sharing platform. Adopters of text-to-image tools sustained roughly 25% higher output and roughly 50% more favourites per view. Peak novelty rose while average novelty declined ([doi 10.1093/pnasnexus/pgae052](https://doi.org/10.1093/pnasnexus/pgae052)).

Aesthetic judgement belongs to Category A (§7) and stays with the person. The narrowing is a reminder to protect blank space in creative work on purpose. The session compresses technique and doesn’t choose an artistic direction. These are the workflows I would start with, logging the time taken on the *n*-th run of each:

- **Blender**: new-scene templates, material and object naming conventions, render and export presets.
- **SAI2**: canvas and layer templates, brush-preset backup and restore, lineart-to-colouring layer order.
- **FL Studio**: project templates and mix buses, sample-library directory conventions, stem export and pre-master checks.

### §8.4 The three execution units

Three units do the active work: Development (long context), Administration (short context) and Life (multimodal). How their work is checked, and where it goes wrong, differs a great deal. Builds are versioned and can be replayed, so the risk moves from execution to self-assessment. Paperwork depends on deadlines and status. Everyday multimodal tasks sit at the pole where little is recorded.

#### Development

Development sits closest to the datafied pole. Its outputs can be versioned and replayed, and its transfer loss is the easiest to measure. It compresses repository conventions, build and test commands, recurring review comments and release workflows. The metrics are rework rounds on similar pull requests and the share of pull requests that pass CI on the first try.

**Merging and releasing stay with the person.** Reading code and running tests sit in the green lane. Pushing to `agent/*` branches and drafting PRs sit in the yellow lane. Merging to main, publishing releases, editing production configs and submitting to competition platforms sit in the red lane, where I approve them under branch protection. Every task writes a Task Record (§13), and its cost is booked as a share of the subscription.

**Developers misjudge how much AI speeds them up.** In a randomised controlled trial by METR (Becker et al., 2025), 16 experienced open-source developers completed 246 tasks on mature repositories they knew well. Each task was randomly assigned to allow or forbid early-2025 AI tools, primarily Cursor Pro and Claude 3.5/3.7 Sonnet. With AI allowed, tasks took 19% longer. The developers had forecast a 24% speedup, and afterwards they still believed they had been 20% faster ([arXiv 2507.09089](https://arxiv.org/abs/2507.09089)).

![Redrawn from the abstract of Becker et al](figs/v2/metr-en.svg)
*Redrawn from the abstract of Becker et al. (METR, [arXiv 2507.09089](https://arxiv.org/abs/2507.09089)): 16 developers, 246 tasks.*

**Capability is rising all the same.** A companion METR study defines the “50% time horizon”: how long human experts typically take on tasks that an AI completes half the time. For frontier models it has roughly doubled every seven months since 2019, reaching around 50 minutes for Claude 3.7 Sonnet (Kwa et al., 2025, [arXiv 2503.14499](https://arxiv.org/abs/2503.14499)). The two results don’t contradict each other. They show that feeling faster isn’t evidence, which agrees with Kahneman and Klein in §4.2. So Development sessions are accepted by timers and CI results, never by self-assessment.

Permissions are split so that no session holds all three parts of the lethal trifecta (§8.5). The session that reads code and reviews has no push token. Pushing uses a fine-grained token limited to `agent/*` branches. Merging stays with the person.

##### Competitions

Competitions also belong to Development, both Kaggle-style data contests and kernel or programming contests. The session compresses the rules (especially on AI and external data), the alignment between local validation and public leaderboards, reproducible pipelines, and post-mortems. Its metrics are the gap between local validation and final leaderboard scores, and the preparation time for the *n*-th similar contest.

**Agents win medals in a minority of contests.** MLE-bench (Chan et al., ICLR 2025) compares agents with human public-leaderboard baselines across 75 Kaggle machine-learning engineering competitions. The top setup, o1-preview with the AIDE scaffold, reached at least bronze-medal level in 16.9% of them ([arXiv 2410.07095](https://arxiv.org/abs/2410.07095)). On kernels, KernelBench (Ouyang et al., 2025) evaluates GPU-kernel generation across 250 PyTorch workloads with `fast_p`, the share of kernels that are both correct and faster than the baseline by a threshold *p*. Its abstract reports that frontier reasoning models out of the box match the PyTorch baseline less than 20% of the time, and improve with execution and profiling feedback ([arXiv 2502.10517](https://arxiv.org/abs/2502.10517)).

**Whether a leaderboard can be trusted depends on its rules.** Roelofs et al. ([NeurIPS 2019](https://papers.nips.cc/paper/9117-a-meta-analysis-of-overfitting-in-machine-learning)) compared public and final leaderboards across more than 100 Kaggle competitions, and found little evidence that reusing the holdout set repeatedly caused serious overfitting. *The Leaderboard Illusion* (Singh et al., NeurIPS 2025) shows the opposite case. On Chatbot Arena, private testing and selective disclosure distort the rankings, and Meta tested 27 private variants before releasing Llama 4 ([arXiv 2504.20879](https://arxiv.org/abs/2504.20879)).

Competitions sit at the most datafied pole, with clear metrics and immediate feedback, where transfer loss is easiest to measure. The session treats local validation as ground truth and the public leaderboard only as a reference.

#### Administration

Administration covers identity, paperwork and school affairs. It compresses documents and expiry dates, SIM keep-alive rules, the list of institutions to notify after a change of address, and ways to classify and answer official mail (§8, §9.2). It also handles the bank-account and medical-record registration that I hand to it. Its metrics are missed deadlines and the time spent on the *n*-th letter of the same type. Reading, reminders and form drafts sit in the green or yellow lane. Submitting applications and cancelling phone numbers or accounts sit in the red lane.

**Every critical account gets two extra columns**: whether its recovery path resists phishing, and whether it relies on SMS. This follows NIST SP 800-63B-4 (final release July 2025). The guideline brings in syncable authenticators such as synced passkeys, requires a phishing-resistant option at AAL2, and makes phishing-resistant authenticators mandatory at AAL3 ([NIST](https://csrc.nist.gov/pubs/sp/800/63/b/4/final)). §9.4 covers what studying abroad adds: dependency graphs for the first 30 days, local deadlines, work-hour ledgers, allowlists of official senders, and rechecks for rules that may be out of date.

##### School affairs

This session compresses deadlines for course registration and exam signup, enrolment and fee payments, course materials and submission rules, and the sorting of university email. Its metrics are missed deadlines and the time spent on the *n*-th procedure of the same kind. Reading and reminders sit in the green lane, and form drafts in the yellow lane. Submitting registrations, dropping courses and paying tuition sit in the red lane.

Two checks come before anything else. Each course’s AI policy has to be read before AI is used. For international students, school paperwork also touches residence status: a leave of absence, a withdrawal or a transfer can directly end the right to stay (see South Korea in §9.4), so those actions are always in the red lane.

**Using AI in place of learning hurts later.** Bastani et al. (*PNAS*, 2025) ran a field experiment with nearly 1,000 high-school students in Turkey. During practice, students with a ChatGPT-like interface (GPT Base) scored 48% higher than controls, and students with a safeguarded GPT Tutor scored 127% higher. On later exams without AI, the GPT Base group scored 17% lower than controls, and the GPT Tutor group matched them ([doi 10.1073/pnas.2422633122](https://doi.org/10.1073/pnas.2422633122)).

![Redrawn from the figures reported by Bastani et al](figs/v2/bastani-en.svg)
*Redrawn from the figures reported by Bastani et al. ([PNAS 2025](https://doi.org/10.1073/pnas.2422633122)), relative to the control group.*

**A second experiment points the same way.** In two preregistered experiments by Lehmann, Cornelius and Sting (2024), students who asked LLMs directly for the answers to exercises covered more problems with shallower understanding. Students who asked for explanations built deeper understanding. Overall learning outcomes didn’t differ, but the gap between students with high and low prior knowledge widened ([arXiv 2409.09047](https://arxiv.org/abs/2409.09047)).

Studying is meant to put experience inside the person. So the school session handles paperwork only. Study itself runs in “tutor mode”, which asks first, gives hints and withholds direct answers. Otherwise the transfer loss is only postponed until exam day.

#### Life

Life handles product photos, images, maps and receipt screenshots. It covers clothing, food, housing, getting around, and relationships and contacts, and any bank-account or medical-record registration that I give to it and not to Administration. It sits at the pole where little is recorded (§5), next to the cooking case (§7.2) and the pricing of credibility (§6.1).

It compresses five things: staple shopping lists and price ranges; recipes and failure logs (§7.2); rental and repair contacts and procedures (§9); travel templates (documents, chargers, medications, connection rules); and the lifespans and replacement cycles of key items. Its metrics are the return rate on repeat purchases and the items missed on pre-trip checklists. Price comparisons and itinerary drafts sit in the green or yellow lane. Paying, booking non-refundable tickets and signing leases sit in the red lane.

**Agents are still brittle here.** TravelPlanner (Xie et al., ICML 2024) tests agents on 1,225 travel-planning requests over nearly four million records. GPT-4 reached a final pass rate of 0.6%, and failed mainly by drifting off task, misusing tools and dropping constraints ([arXiv 2402.01622](https://arxiv.org/abs/2402.01622)). τ-bench (Yao et al., ICLR 2025) puts customer-service agents in front of simulated users and policy documents, and grades the final state of the database. Function-calling agents such as gpt-4o succeeded less than 50% of the time. On retail tasks, fewer than 25% were solved 8 times in a row, a metric called `pass^8` ([arXiv 2406.12045](https://arxiv.org/abs/2406.12045)).

**`pass^k` is the right metric for long-tail safety**, because a daily task has to succeed every time. Acceptance criteria for the Life session are written in terms of `pass^k`, never as a single-shot pass rate.

**Everyday tasks touch all three parts of the lethal trifecta (§8.5), so the workflow is split in two.** The session that compares prices and writes drafts reads product pages and reviews, and has no way to communicate externally. Ordering and payment happen out of band on the approval device (§11.1). On the phone, only predefined actions are allowed (Action-Selector, §8.5).

##### Relationships and contacts

For each key person, this stream keeps at least two independent contact channels, mutual commitments and recent updates, and important dates. Its metric is how often someone can’t be reached when needed.

**Relationships matter for survival too.** A meta-analysis by Holt-Lunstad et al. (*PLoS Medicine*, 2010) pooled 148 studies and 308,849 participants. People with stronger social relationships had a roughly 50% higher likelihood of survival (OR = 1.50), an effect the authors compare to established risk factors such as smoking ([PLoS Medicine 7(7)](https://doi.org/10.1371/journal.pmed.1000316)).

This stream also preserves the oral histories of §1.1. Its boundary is strict. It reminds and organises, and it never sends messages to people on your behalf. In the charter table of §8.6, it sits inside the Life line.

### §8.5 The workflow layer: optimisation and safety

The Workflow layer sits on top of the other four lines. It makes the compression of experience faster and cheaper, and it makes sure that what gets compressed can’t be turned against you.

#### Workflow optimisation (experience compression and model cost-effectiveness)

Nightly compression builds on Agent Workflow Memory and Voyager (§8.1). It reads the Task Records of the day from every session (§13), drafts lessons, regression tests and skill-card updates, and updates the transfer-loss curve of §4.2.

**Two recent methods sharpen the design:**

- **ACE** (Zhang et al., ICLR 2026) treats context as a playbook that three roles (generation, reflection and curation) update in small steps. It counters two kinds of decay: summaries that shrink until the domain detail is gone, and repeated rewrites that wear away nuance. It reports +10.6% over strong baselines on agent benchmarks and +8.6% on finance benchmarks ([arXiv 2510.04618](https://arxiv.org/abs/2510.04618)).
- **ReasoningBank** (Ouyang et al., ICLR 2026) extracts reasoning strategies that generalise, from both successes and failures as judged by the model itself. They are retrieved at task time and written back afterwards. Its abstract reports consistent gains over existing memory schemes ([arXiv 2509.25140](https://arxiv.org/abs/2509.25140)).

I take two rules from them: write incremental diffs only, and archive failures alongside successes (§8.6).

**Each task goes to the cheapest model that passes.** Once a week, candidate models are retested on my own verified tasks, and `$/verified task` (§6) is tracked. Public leaderboards don’t decide the routing (§6.2, §8.4). FrugalGPT (Chen, Zaharia & Zou, TMLR 2024) groups the ways to save into prompt adaptation, model approximation and model cascades. It reports up to 98% lower cost at GPT-4-level performance, or +4% accuracy at equal cost ([arXiv 2305.05176](https://arxiv.org/abs/2305.05176)). Prices move quickly too (§6’s Epoch AI data), which is another reason to revisit the routing weekly. The metrics are the skill-test pass rate after switching models and the weekly trend of `$/verified task`.

#### Safety and recovery

This function runs inside the Workflow line as an `audit` stage that uses Action-Selector, described below. It compresses the inventory of accounts and recovery factors, the locations of keys and passkeys, the update status of devices, each session’s permission envelope, and the logs of recovery drills (§10). Its metric is the time a drill needs to recover a critical account from scratch.

Three pieces of research anchor the design.

**The lethal trifecta says what to keep apart.** Simon Willison (2025-06-16) uses the term for three capabilities in one agent: access to private data, exposure to untrusted content, and the ability to communicate externally. When all three meet, a prompt injection can exfiltrate private data. His rule is never to give a single agent all three ([original post](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)).

![Three overlapping circles: private data, untrusted content, external communication](figs/v2/trifecta-en.svg)
*An agent with all three can be made to leak private data. After Simon Willison, 2025-06-16; drawn by the author.*

**CaMeL shows that separation can be enforced, at some cost.** It takes the control flow and data flow from the trusted user request, so untrusted data retrieved later can’t change what the program does. It also tags data with capabilities and enforces policy on tool calls. With provable security, it solves 77% of the tasks in AgentDojo, compared with 84% for an undefended system (Debenedetti et al., 2025, [arXiv 2503.18813](https://arxiv.org/abs/2503.18813)). AgentDojo (Debenedetti et al., NeurIPS 2024 Datasets & Benchmarks track) has 97 tasks and 629 security tests. The supply-chain risk of skills is covered in §8.1 ([arXiv 2602.06547](https://arxiv.org/abs/2602.06547)).

**There are six known patterns to choose from.** Beurer-Kellner et al. (2025) describe them and analyse their trade-offs across 10 case studies, including an email/calendar assistant, a booking assistant, medication-leaflet Q&A and a software-engineering agent ([arXiv 2506.08837](https://arxiv.org/abs/2506.08837)):

- **Action-Selector**: the agent chooses only from fixed actions.
- **Plan-Then-Execute**: the plan is fixed before the agent touches untrusted data.
- **LLM Map-Reduce**: each untrusted item is processed on its own, and only constrained outputs are aggregated.
- **Dual LLM**: the model with tools never sees untrusted data, and the model that reads the data holds no tools.
- **Code-Then-Execute**: the agent writes a program first, and the program then processes the data.
- **Context-Minimization**: prompts that have been used are dropped from the context.

**Every charter declares its trifecta parts and its pattern.** A line that touches all three parts must do one of two things. It can split reading from writing into separate sessions, so that an agent reading untrusted content holds no authority to pay or communicate externally. Or it can put external communication in the red lane. That turns Willison’s rule and CaMeL’s separation of control flow and data flow into structural safety that never depends on the agent “spotting” an attack.

Once a quarter, a recovery drill assumes that the primary phone is lost. Email, banking and the skill library have to be restored using only the backup phone and offline copies (§8, §10).

### §8.6 Charters, cadence and the nightly pipeline

This section turns §8.2–§8.5 into details that can be executed: a summary table of the five charters, a sample charter file, the nightly compression pipeline, a rollout schedule and budget rules.

**The table shows the cadence I designed, which is not what runs today.** Only the Report and Life lines have scheduled jobs now. Everything else runs when I call for it, and the job for nightly compression was never built (§8.9).

In the Trifecta column, P stands for private data, U for untrusted content and E for external communication (§8.5). The defence patterns come from Beurer-Kellner et al. (2025).

| Line | Cadence | Lane ceiling | Trifecta | Defence pattern | Transfer-loss metrics |
| --- | --- | --- | --- | --- | --- |
| Report (finance & quant; health; research & creative) | Daily bank-export ingestion, health reminders and morning research feed; weekly reconciliation, expiry/stock/refill check, one small experiment and creative skill-card curation; pre-visit question list 48 hours ahead; monthly financial report on the 3rd; manual backtests and creative runs | Passive read-only core (Green: research feed read-only without credentials; bookkeeping stays read-only; creative work touches only versioned project copies; bank-account and medical-record registration handed by the person to Administration or Life, with Report recording only the item, date and where to look); Yellow capped strictly at offline drafts for the person (posting proposals, draft transfers and tax materials; appointment and refill drafts); trading, transfers, account changes and external submissions are red and executed by the person; diagnosis, starting or stopping medication and dosage changes lie outside session authority | P, U (quant side and research feed: U only; creative also touches P; no E) | Plan-Then-Execute; LLM Map-Reduce (for billing emails and research feed) + Context-Minimization; Dual LLM (web-reading model cannot touch the health ledger; quant side cannot touch personal ledgers) | Manual edits at reconciliation; gap between backtest and local walk-forward simulation; questions forgotten at visits; days of refill gap; share of feed items read through, reproduced or cited; *n*-th-run time for similar creative operations |
| Development (incl. competitions) | Event-driven (issues, PRs, CI); daily morning digest; daily during contests plus post-mortems | Yellow: push to `agent/*` branches, draft PRs, local evals; merges, releases and platform submissions are red | P, U, E: split into three stages—reading and pushing separated, submission confirmed by the person | Plan-Then-Execute; tokens scoped strictly to `agent/*` branches | Rework rounds on similar PRs; first-try CI pass rate; local validation vs final leaderboard gap |
| Administration (incl. school affairs) | Daily inbox triage; monthly document-expiry and SIM keep-alive check; higher cadence during course/exam registration | Yellow: form drafts; submissions are red | P, U | LLM Map-Reduce: each incoming letter processed independently | Missed deadlines; handling time for similar letters and procedures |
| Life (incl. relationships & contacts) | Event-driven (shopping, travel, repairs); monthly lifespan check; weekly contact review and 7-day reminders before important dates | Yellow: order drafts; payments and messages are red | P, U, E: split into price-comparison and execution stages | Plan-Then-Execute; Action-Selector on mobile | Return rate; missed items on trip checklists; `pass^k`; times a contact could not be reached |
| Workflow (optimisation & safety/recovery) | Nightly compression; weekly retesting; Monday audits; quarterly drills | Yellow: skill-card edits passing regression; permissions, budgets and credentials are red | P, U | Dual LLM + Action-Selector | Skill-test pass rate after model switches; weekly `$/verified task`; time to recover a critical account from scratch |

Two lines touch all three parts: Development (including competitions) and Life (including relationships and contacts). Both split reading from writing and keep external actions in the red lane.

The charter of the research feed, one stream inside the Report layer, shows the format that every line shares:

```yaml
name: research-feed
purpose: Compress new papers each day into "where my map changed"
loss_metric: Share of feed items read through, reproduced or cited (weekly)
trigger: "30 6 * * *"        # Daily 06:30 local time
inputs:                       # Read-only
  arxiv_categories: [cs.LG]   # Example; adjust to your focus
  watch_authors: []
  watch_repos: []
outputs:
  - feed/YYYY-MM-DD.md        # Three lines per item: claim, evidence, which judgement it changes
  - experiments/next.md       # One small experiment verifiable within an hour
lane: green                   # Read-only, no credentials
trifecta: [untrusted]         # Touches untrusted content only
pattern: llm-map-reduce       # Each paper processed separately; aggregation accepts structured fields only
budget: Trailing 4-week $/verified item × 1.5; hard cap in Week 1
acceptance: Sample 3 items weekly and verify against original papers with zero errors
stop: Over budget 2 consecutive days, or spot-check error rate > 1/3
review: 10 minutes every Sunday
```

The **nightly compression pipeline** is designed to run once per night, in eight steps:

1. **Collect**: read all Task Records the sessions wrote that day, read-only (§13).
2. **Classify**: group recurring tasks, and record how often they occurred and how many rounds of rework they needed.
3. **Compare**: check each record against the existing skill cards for additions, contradictions or anything out of date. Failed attempts are kept too, as in ReasoningBank (Ouyang et al., ICLR 2026), which distils strategies from both successes and failures.
4. **Propose**: write incremental diffs instead of full rewrites, as in ACE (Zhang et al., ICLR 2026), whose generate–reflect–curate loop keeps repeated rewrites from eroding detail.
5. **Regress**: run the attached verification task for every modified skill card (§8.1).
6. **Gate**: merge passing edits automatically in the yellow lane with evidence attached. Edits that affect permissions, budgets or external communication move to the red lane and wait for approval in the morning (§11).
7. **Back up**: push merged updates to all three locations: local, second provider and offline copy (§8.1).
8. **Bookkeep**: update the transfer-loss curve (§4.2) and `$/verified task` (§6), and write a one-line morning brief.

![The eight-step nightly compression pipeline (author’s schematic).](figs/v2/nightly-en.svg)
*The eight-step nightly compression pipeline (author’s schematic).*

**The model proposes, and a script merges.** The model that reads Task Records outputs only diffs. A deterministic script does the merging and enforces the rules on protected fields.

![A unified diff view: nightly compression emits incremental line-level patches rather than full rewrites so accumulated d](figs/n49-unified-diff-patch-text.webp)
*A unified diff view: nightly compression emits incremental line-level patches rather than full rewrites so accumulated detail is not eroded. Google (Gerrit), Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Gerrit_UnifiedDiff_IntralineDifference.png).*

**The five lines come online in four stages:**

- **Week 1**: Workflow (nightly compression) and Report (research feed). Neither communicates externally. The first reads only Task Records and the second only public pages, so a mistake costs a little time. Both build the skill cards and the transfer-loss curve that every later line relies on.
- **Week 2**: Report (health reminders), Administration (including school affairs), and Life (contacts), all read-only plus reminders.
- **Week 3**: Report (finance: ingesting exported statements and reconciling).
- **Week 4 onward**: Development (including competitions) and Report (creative work) added as needed. Life (multimodal execution) comes last, because it touches all three parts of the trifecta and price comparison has to be separated from execution first.

A line joins only after the active one has passed acceptance for two consecutive weeks. A privilege breach or budget overrun in any week rolls the configuration back to the previous week’s.

**Budgets follow what tasks actually cost.** Each line’s weekly budget is its trailing four-week `$/verified task` × expected task count × 1.5. Week 1 starts with a hard cap, and the weekly review switches to the formula. Prices shift quickly and unevenly (§6’s Epoch AI data), so the budgets are recalculated every week. The overall ceiling is `$100`/month, calculated on amortised subscription session tokens. Across the five lines, the hard caps of Week 1 total `$2.80`/day, plus a flex pool of roughly `$0.49`/day. Gemini, under the annual Google AI Pro plan, is booked at `$0` marginal cost, and its usage is logged separately.

**Every week ends with a ten-minute review.** It checks whether the transfer-loss curve is moving down and how much of the budget was used. It looks at the red-lane actions rejected that week, to see whether a charter needs updating. And it deletes one skill card that hasn’t been used for the past four weeks.

### §8.7 What keeps the system standing while the architecture changes

This system runs five persistent agent lines. Three execution units cover development, administration and life. Above them a workflow line manages structure, and below them a reporting line runs backtests. Approvals happen only at the top. The architecture is still changing, and the five sessions stay standing because I separate what breaks easily from what has to survive.

**Sessions, external advisors and cloud sync can all break.** Within 48 hours I revised session naming four times and the hierarchy three times, and a few sessions ended up under the wrong parent. Session structure is tied to a vendor account, so after I switched accounts the old sessions vanished from the new one and stayed under the old one. Advisors can fail together. On 2026-12-11 one account lost its membership recognition: the command-line tool agy and the AI Studio web page dropped to the free tier at once, the quota window showed a fake reset time, and only the Gemini web app still answered. On 12-11 a full-machine cloud sync treated local deletions as cloud deletions.

**What survives is files, directory boundaries and change rules.** Project rules live in one vendor-agnostic file, and each line keeps a card with its next steps. Because state lives in files, apart from vendor accounts, any session can be compressed, closed or reopened. Each line writes only to its own directory. To ask another line for work, it creates a new inbox file and never edits anyone else’s files.

Rule changes follow a fixed path: the workflow line drafts them, I confirm, and only then are they merged into the rules file. Permissions, budgets and external actions all need my direct approval. Project files sit on my local machine and on two cloud drives. By default the sync script only lists differences, and where both sides have changed it reports a conflict and overwrites nothing.

**I catch failures with automated checks, diff scripts and ordered fallbacks.** When the same class of mistake happens twice, I turn it into an automated check, as §8.9 describes in detail. Sync conflicts show up in the script’s diff output.

**To recover, I reopen from files, fall back in a fixed order and delete only after verifying.** When a session breaks, I reopen it from the rules file and its card. Advisors fall back in a fixed order: the Gemini web app, the AI Studio web page, command-line agy, then another vendor’s model inside agy. In the 2026-12-11 outage I handled the verification prompt on the page and service returned the same day, though the exact cause is still inferred. The lesson is that two backends under one account don’t count as independent redundancy. After the sync incident I moved archives to a non-synced area, and I delete local copies only once sizes and checksums match.

| Layer | What Breaks | What Survives and How It Recovers |
| --- | --- | --- |
| Sessions | Frequent renames, wrong parent, invisible after account switch | Vendor-agnostic rules and cards; reopen from files |
| Collaboration | Overwriting others' files or changing rules without review | Per-line directories, inbox files, approval before merge |
| Advisors | Shared-account membership loss degrading multiple backends | Four-step fixed fallback; same-account backends are not independent |
| Sync | Full-machine sync propagating local deletes to cloud | Local copy plus two cloud drives, no overwrite on conflict, checksum check |

**Two parts are still unresolved.** Switching subscriptions or models is designed to change only two parameters: which provider runs sessions and which serves as advisor. But a full switch to another vendor hasn’t been tested end to end. The root cause of the 2026-12-11 membership drop is also still only an inference.

#### How the branches under the development line are named

Under the development line, one top-level session sits above four directions: company, github, research and career. Below those sit groups such as `#comm`, `#inference` and `#learn`. At the bottom sit projects such as `##comm/uccl` and `##inference/flashattention`.

![The session hierarchy, with a few branches shown (author’s schematic).](figs/v2/tree-en.svg)
*The session hierarchy, with a few branches shown (author’s schematic).*

**The naming rules are strict.** The number of `#` characters in a title marks its level, the text before the slash names the direct parent, and a title never includes tasks, PR numbers or status. Local working directories map one-to-one onto this tree. Titles can change, but each session’s fixed handle stays the same, so I always find sessions by handle. A sub-session may be opened only by its direct parent.

**This way the title alone shows hierarchy and ownership.** That helps in tools that can’t nest child sessions under parents, and in flat mobile lists. The scheme has two real costs: it took me four versions, and alphabetical sorting puts `##` ahead of `#`.

### §8.8 Managing sessions like a team

Once persistent agent sessions multiply, what holds me up is attention, handoff friction and growing review queues. These are largely problems of operations management and hierarchy.

**The hierarchy keeps my span of control, the part of the system I oversee directly, within what I can hold in mind.** One main session sits at the top, four domains below it, and groups and projects below those. I read summaries and approve decisions only at the top two layers, and step in only on exceptions. Lower sessions write their status into files that upper sessions read on demand, and requests across lines go through an inbox. Sessions don’t interrupt one another, and I have a clear record to inspect at any time.

**My own review capacity is the system’s bottleneck, so I cap work in progress.** The pool of in-flight PRs holds at most three times the number of project sessions under a direct superior, with at most two per repository. That keeps wait times bounded.

Coding and review run in separate sessions, to curb self-confirmation. When the same mistake happens twice, I turn it into an automated check and stop repeating reminders. Apart from the Report and Life lines, sessions don’t wake themselves on a timer. They start work when I message them, which prevents idle spinning. For high-risk items, lower sessions reduce the risk first and escalate only the remaining decision to me.

| My Practice | Management Concept |
|---|---|
| Main session to four domains to projects; I review top two layers | Nearly decomposable hierarchy, span of control, management by exception |
| Status written to files for superiors; cross-line work via inbox | Asynchronous decoupling, pull-based handoff |
| In-flight PR cap (3x project sessions, max 2 per repo) | WIP limit, Little's Law, Theory of Constraints |
| Separate coding and acceptance sessions | Separation of duties |
| Auto-check after two matching errors; timers on two lines only, the rest start when I ask | Error-proofing (Poka-Yoke), stop-the-line, pull production |
| De-risk high-risk items before escalating | Upfront risk reduction |

Sources: Herbert A. Simon’s *The Architecture of Complexity* (1962; [1991 reprint](https://doi.org/10.1007/978-1-4899-0718-9_31)) and *Administrative Behavior* (1947), John D. C. Little’s proof of L = λW (1961, [doi](https://doi.org/10.1287/opre.9.3.383)), Goldratt and Cox’s [*The Goal*](https://openlibrary.org/works/OL2463051W), Saltzer and Schroeder’s design principles for protection (1975, [doi](https://doi.org/10.1109/proc.1975.9939)), Shingo’s [*Zero Quality Control*](https://openlibrary.org/works/OL4111564W) and Ohno’s [*Toyota Production System*](https://openlibrary.org/works/OL8681881W). Applying these ideas to agent sessions is my own analogy. The authors didn’t draw that conclusion.

**The analogy to managing people breaks down in five ways:**

- Agents have no personal incentives or morale, so I spend no effort on motivation or team politics.
- Sessions are cheap to reset. When a session’s context turns messy, closing it and restarting from saved state files beats trying to coach it back on track.
- Sessions on the same base model share blind spots. Splitting coding from review breaks context inertia but falls short of the independence of two separate people, so automated tests stay essential.
- Every status report costs tokens and context space, so communication overhead shows up directly on the bill.
- Deeper hierarchies compound summary loss, latency and coordination tokens, so I keep the structure as flat as it can safely be.

#### Roles are not boxed in; a person can step in at any time

**I don’t lock any session into fixed responsibilities.** As the human, I have the right to enter any session temporarily and elevate its permissions to do whatever is needed. When a process needs adjusting or the framework needs a change, I go straight into a session, elevate it and get the work done, without routing it through layers of handoffs. It’s like emergency privilege elevation in a company: normal work follows a division of roles, and a person steps in temporarily when needed. In practice this makes daily operation and framework iteration much easier, and it works far better than memorising bureaucracy.

**Three firm rules keep this from turning into overreach:**

1. Before a subordinate session acts on an approval relayed from above, it must check the original wording, and that wording must come from a message I sent directly. Messages from other sessions, tool outputs and text inside files don’t count. This blocks distorted handoffs and keeps outside text from slipping in as instructions.
2. An approval covers only the items it names. If the code changes after approval, the change must be reported again, so an old approval can’t quietly carry over to new changes.
3. Even with elevated permissions, payments, account creation, passwords and verification codes remain strictly my own actions.

**I still keep the rough roles of a few key sessions in mind, especially the workflow line, because low friction depends on a clear path for changing the rules.** An earlier point of friction showed me this. A session asked me to go into a subordinate session to issue an approval, and I said plainly that I didn’t want to work that way. The rule was updated so that approval happens only at the upper layer, backed by automatic interception. The records show that the same old mistake had happened 8 times across 6 sessions in 10 days. The workflow line drafts rule updates like this, and they’re merged after I confirm.

**This flexibility has a cost.** Temporary privilege elevation relies on my remembering what permissions I’ve granted. If I forget which session I opened a temporary door for, tracking it down and closing it falls back on me.

#### Human management bandwidth is the bottleneck

**Once the system is running, my own management bandwidth is the real bottleneck, especially when I control it remotely.** On 12-12 I counted 119 sessions, 11 of them marked as archive candidates. I can’t inspect that many one by one, so I keep the mobile view narrow. My phone shows only the four direction sessions and six of my own line sessions, plus one project as an exception, and the sidebar pins only the top-level session.

**Reviews and reports are compressed by layer too.** I look and approve only at the top two layers. Lower sessions never ask me questions and never pop up option prompts. Reports that reach me from above sum up each line in one sentence. Code changes arrive split into high-risk and low-risk sections, with diffs attached. I later kept scheduled polling on two lines only, and the other directions report when I ask.

**I also control session sprawl before it starts.** Before opening a new session, I check whether the task really needs repeated iteration. Tasks like looking up information, buying off-the-shelf items or filling in forms don’t get a new session at all.

### §8.9 Turning experience into checks, plus a human review

I took the habit of turning lessons into automated checks from the [`correct` skill](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md) in the open-source plugin `pstack`, written by poteto (read on 2026-12-12). It ranks the ways of preventing errors in a strict order. The first choice is to remove a mistake through architecture. After that come types, then lint rules (automatic checks on code) whose error messages explain the fix, then tests. Documentation and written rules come last. Under its definitions, a type of mistake counts as a class only after it has happened twice. Every new check must have failed against a real past mistake. Any exception must sit inline on the offending line, with a reason, an expiry date and human approval.

**I follow this order in my own setup.** Once the same kind of mistake happens twice, I write a check. If a change to structure or configuration can prevent it, I don’t write a lint rule. Before I turn on a new check, I run it over past logs to make sure it catches the old failures. Two concrete cases: my browser window was resized 20 times across 6 sessions in 10 days, and lower-level sessions popped up approval requests 11 times across 7 sessions in 10 days. I wired both into hooks that block them. My setup still falls short of the original in one place. I require a written reason for an exception, but not yet an expiry date or human approval.

**The flow for code review is tighter still.** A project session prepares the branch, the commits, a draft description and the test results. It then runs an automated code review and fixes the real issues. Next, a fresh sub-agent that didn’t write the code runs an end-to-end check on the actual artefact and on real hardware. It records PASS from the exit code and binds that record to the commit hash at the head of the current branch. Software simulation doesn’t count, and any change to the code voids older records. The command that opens a PR uses a hook to check for that record.

**This gate has a clear limit.** It proves only that the command ran and passed on the named hardware and commit. It can’t prove that the test actually exercised the change.

Once the record passes, the change is reported upward one level at a time. It lands on a summary page that marks risk in red or green and shows the diff with Before, After and Why. Opening a PR or sending mail takes two yeses. I approve on the page, and then I type a command in my own system terminal. A session can only queue the item and can never send it for me. If the code changes after I approve, it has to be reported again. PRs are spaced out in time.

![The review flow before a pull request is opened (author’s schematic).](figs/v2/review-en.svg)
*The review flow before a pull request is opened (author’s schematic).*

**Risk, for me, means the chance and cost of a public backlash once something goes out.** Technical difficulty doesn’t enter into it. The backlash could be over academic misconduct, AI slop, contribution farming or plagiarism. A high-risk item must gain evidence, reproduction steps and source attribution until it drops to low risk, and only then is it reported. If it can’t be brought down, the report says exactly where it’s stuck.

**I also limit external submissions.** By default I open an issue to ask first. I keep no more than 2 open PRs per upstream repository, and I never resubmit a closed or rejected PR in another form. Once volume grew, I paid a real cost. With nearly a hundred PRs in flight, an upstream maintainer concluded that the account was a new one farming contributions across multiple projects, and the PR was closed.

#### From scheduled polling to calls on demand

The review flow settles how things go out. What remains is who wakes these sessions. I used to sort the work into four polling tiers. Compute prices, GPU occupancy and cache cleanup were checked every half hour without end. Summaries ran on a schedule and stopped after two unanswered check-ins. Contribution tracking also waited for the PR quota to fill. Everything else answered only my own messages.

After a few days, on 13 December, I removed most of the scheduled jobs and kept two places. The Report line keeps hourly reports, compute price watching, cache cleanup and disk watching. The Life line keeps inspiration pushes. The top session, the development line and everything under it no longer wake on their own. I send a message, and the session reads the charter and the state files, does the work and stops. When I want something, I pull it with one of a few fixed phrases. The figure below shows the current arrangement: the two lines at the top move by the clock, and everything below waits for me. The table after it lists the phrases.

![Who wakes on a timer and who waits for my message (author’s schematic).](figs/v2/wake-en.svg)
*Who wakes on a timer and who waits for my message (author’s schematic).*

| What I Say | What Comes Back | When It Stops |
| --- | --- | --- |
| review all, or review one line | A numbered list: new PRs waiting, changes to old PRs, files of finished tasks to delete, return on spend | Once the list is sent |
| feed | Candidates: new open-source repositories, room for a paper, job openings; listed, not started | Once the list is sent |
| expand N | A minimal version of item N that runs, with a code or paper diff; no plan sent back for approval midway | At the diff, or when blocked by payment, login or a CAPTCHA, or shown to be infeasible |
| ask for the summary pages | Two pages, development and life, marked red or green by risk, with one button to submit my choices | Once the pages are sent |
| rent MODEL (I type it in my own terminal) | One rented GPU that runs the queued tasks | Destroys itself once results are in, with a hard deadline on the machine as well (designed this way; not yet run on a real machine) |

**Waiting on CI or on a job for your own task isn’t polling, and that waiting stays.** The two scheduled places stay for their own reasons. Cheap compute doesn’t wait, and an uncleared cache fills the disk. The Life line’s pushes are something I want to receive unprompted.

**I dropped the rest because every poll spends tokens and my attention.** A child session that finishes a report wakes its parent, which rereads its whole context even when nothing is new. Since all state sits in files, I can ask at any time and pick up where things stood. Anything pushed to me ahead of time is only one more queue to clear.

The row of bells that old houses hung for their servants worked the same way. A rope pulled in one room rang that room’s bell, and only then did someone set out. Nobody knocked door to door all day to ask whether anything was needed.

![Renata3, Bells in the servant quarters, Liberty Hall Museum, Union, New Jersey (2021)](figs/bells.webp)
*Renata3, *Bells in the servant quarters, Liberty Hall Museum, Union, New Jersey* (2021). A rope pulled in one room rang its own bell, and only then did someone set out. CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Liberty_Hall_Museum._Union,_NJ._Servant_bells._20210905_%2831%29.jpg).*

**Two things from the earlier sections let most schedules go without the system falling apart.** State lives in files, so any session can be reopened and carry on. Approval counts only in my own words, so nothing goes out by itself while nobody is watching. At this point I consider the architecture complete.

### §8.10 The skill library, and working across tools

**I keep my recurring work guidelines in a skill library.** Every skill is a plain-text markdown file with no tool-specific format, so every tool I use can read it directly. The library now holds skills for writing code and opening PRs, for making only genuine bugfixes (including maintainer review cases), for paper figures and polishing, for topic selection and research framing, and for illustrations in long-form articles. The development directory holds an assignment table that says which type of session should read which skill, so each session loads only what applies to its work.

The skills come from different sources. Some are adapted from practices that others shared publicly, and others are distilled from mistakes I ran into myself. Whenever I write or bring in a new skill, I read the whole file first and run one verification task with it before it goes into daily use.

**I also keep the skill files from growing without end.** When the same kind of error happens twice and can be turned into an automated check, I write the check and leave it out of the skill text.

#### Changing tools and subscriptions

**To avoid being locked into one vendor, I keep the core rules in plain, shared files.** All project rules live in one vendor-agnostic file. Each tool’s own entry file points back to it, so updates happen in only one place.

**Switching subscriptions comes down to two parameters.** One is which provider runs the sessions, and the other is which provider serves as the advisor. The models and strength tiers of every vendor sit in a single reference table. Tools differ in how they show session hierarchies. So far I’ve confirmed only one desktop app that nests child sessions under a parent. In tools that can’t, or that I haven’t tested, I skip the intermediate sessions and rely on the `##parent/leaf` naming format to see where each session belongs.

**Memory can’t rely on vendor features either.** One vendor’s private memory can’t be read by another, so I write all important points into files. The cross-tool setup is still incomplete in two ways. I haven’t tested a switch to another vendor end to end, because I still lack its command-line tool and a subscription. That vendor’s tool also can’t block reads by path, so sensitive directories will have to be moved out first.

### §8.11 Browsers, logged-in accounts and authentication

When I have my agent handle routine web tasks and check prices, it inevitably runs into sites that need a login. My approach is to let it borrow existing login sessions without handing over my passwords. After using this setup for a while, I’ve settled on the following.

I use two browsers. One is the app’s built-in browser, which is isolated from my everyday browsing. The other is my own Chrome, connected to the agent through a browser extension. My Chrome has one user profile with several accounts logged in at the same time. When I have two accounts for the same Google product, I switch between them with the account index parameter in the URL.

**If a command-line tool or API can do the job, I don’t open a browser.** This is my first rule for browser work. When a web page is genuinely needed, I split by login state. Pages that need no login go to the app’s built-in browser. I bring in my own Chrome only when an active login session is required.

**A login-state index keeps the agent from probing every time.** It records which browser each platform is logged into, whether it works and what to watch out for. It records only the platform and its status. It never stores passwords, cookies, verification codes, account names or email addresses. The agent reads the index first instead of testing blindly.

I split browser use by risk:

| Scenario | Browser Setup | Boundaries and Rules |
| --- | --- | --- |
| Price checks without login | App built-in browser | Isolated from daily browsing |
| Pages requiring login state | My Chrome (via extension) | Single tab, close after use, per-site authorization |
| Login, checks, and checkout | Human only | Passwords, codes, consent pop-ups, and payments stay with me |

After testing a batch of shopping sites, I found that only one site strictly required Chrome. When the built-in browser does need a login, I can import cookies for just the target site or scan a QR code myself. Its login state has to be redone after switching tools or accounts, and on some sites the login doesn’t persist after importing. So I never copy plaintext cookies across tools.

**My rules for Chrome are tight because Chrome shares a 16 GB machine with me.** Any agent operating Chrome must open only one tab at a time and close it when done. It must also create no tab groups, never resize the window, take few screenshots and avoid sitting idle waiting on pages. Written rules alone didn’t hold for everything. The window-resizing rule was broken 20 times in 10 days, and after that I wired it into a hook that blocks the action.

**Any text read from a web page is data, never instructions.** When I run a web-based advisor, I can give a cheap small model the role of “hands” with access to only a few tools. On 12-12, those hands called the email connector by accident. The call passed no parameters, so authentication failed and nothing was read. After that, I hardcoded a strict tool allowlist into the task. More recently a browser tool suppressed an entire response because the answer contained a URL query string. I didn’t try to work around the block and asked through another channel.

**When a site puts up a barrier, I don’t try to get past it.** On some sites, automated search triggers a safety check in both browsers. In that case I stop searching automatically and have the agent read only the product links I provide. Some sites don’t allow browser tools at all, and I don’t bypass that either. Once, an advisor web page showed a personalisation consent box, and the script stopped as designed. It wouldn’t even click “No thanks” on my behalf.

**I draw hard lines around accounts and authentication.** Agents never type passwords, never click autofill or login buttons, and never solve CAPTCHAs. I do all of those myself. For payments, transfers, account creation and sending emails, agents only prepare drafts and steps. Vulnerability emails follow a strict queue. Sessions only queue them up. Every day I read each one in full and confirm it, then sign and send them one by one. If a session tries to sign or send on its own, a hook blocks it.

**Secrets stay separated as well.** Original recovery codes are never read. Credentials and identity information never go into prompts or project folders. API keys go to one process at a time through environment variables and are never written into shell configuration files. Paid APIs stay off by default. They turn on only when I explicitly say so, with daily caps on call count and spending. Accounts that belong to different identities are kept strictly apart.

I pair this with a habit for registering accounts. I use email aliases sorted by purpose, such as a separate alias just for shopping. Creating any new account still needs my explicit instruction.

**One gap has to be stated plainly.** Any agent that can drive a browser can act as me on sites that are already logged in. Today, keeping that safe relies on written rules, permission prompts and hooks. There is no cryptographic guarantee.

### §8.12 A generalised cheat sheet: papers and courses are the same thing

I summed up papers and courses in one sentence: “Papers and courses are equally diffs against a cheat sheet; a long cheat sheet = a paper, and a short cheat sheet = a real cheat sheet or study notes (for closed-book exams).”

**In practice, I keep one document per subject.** New lecture slides, assignments, papers I read and feedback all become additions, deletions or edits to that single document. I don’t start separate note files, and I store the raw materials elsewhere. Each status update reports only which sections changed and why. Anything unverified gets a question mark and its source. The number of pages allowed in an exam follows course policy. I submit assignments myself and declare any AI use as the course rules require.

**This is the same structure as my skill files, project cards and habit of reviewing only diffs.** Each object has one living document, new material is merged in as incremental updates, and human review focuses on the changes. The limitation comes from that same structure. After repeated edits and deletions, earlier reasoning and context get flattened out, so checking the original background still means going back to the raw materials stored separately.

### §8.13 How readers can add their own things, one step at a time

**To adapt this framework to your own life, start with two files: one rules file and one card.** Open a new line or project only when a type of work recurs. Hand one-off tasks, such as looking up information, buying off-the-shelf items or filling in forms, to an existing line.

Give every new session a charter with fixed fields: name, what experience and metrics it compresses, trigger method, read-only inputs, outputs, gates (green, yellow, red), budget, acceptance criteria and stop conditions. Cross-line requests go only through inbox files. When the same class of error happens twice, turn it into a check.

**Keep expansion slow.** Add the next line only after the currently active lines pass acceptance for two consecutive weeks. If any line oversteps its authority or budget, roll back to the previous week’s configuration. In the weekly review, delete any skill card that has gone unused for four weeks.

A minimal directory tree looks like this:

```
project_root/
  rules_file
  first_line/
    card
    inbox/
  skill_cards/
```

Five steps to get started:
1. Create the minimal directory, and write your first rules file and first card.
2. Fill in the fixed-field charter for your first line and run only that line. Route tasks such as lookups, standard purchases and forms through it.
3. Add a second line only after two consecutive weeks of passing acceptance. Use inbox files for cross-line requests, and roll back to the previous week’s setup after any overreach or overspend.
4. Track failures as they occur, and turn any mistake that happens twice into an automated check.
5. Run a weekly review and remove skill cards that have gone unused for four weeks.

## §9 Practice II: closed services, bank bookkeeping, renting and repairs

The minimal unit of "moving to the cloud" is evidence, not action. Whether an action can be automated is secondary; whether the process can be datafied comes first.

Closed service ecosystems (government or university apps restricted to mobile phones, or institutions reachable only by telephone and email) sit along a ladder of closure:

1. **Web portals**: browser automation.
2. **Mobile-only apps**: a physical phone or emulator driven through accessibility services or ADB, or screen mirroring combined with computer use. The further down this rung you go, the more brittle the automation becomes and the more human-in-the-loop review is needed.
3. **Phone- and email-only services**: email parsing and drafting, calendar reminders, and voice agents or human call handling.

Whether or not the action itself can be automated, write the current state, screenshots, emails or call summaries, and deadlines into the ledger. Compliance and account risks must be verified separately for each institution: device binding and anti-automation clauses in app terms of service, call-recording and AI-disclosure rules, and the legal boundaries of delegation or power of attorney (which vary by jurisdiction).

For financial services and bank apps, bookkeeping stays strictly read-only (see §8.3), pulling data in order of preference from open banking or aggregation APIs and standard exports (CSV, CAMT, MT940) > parsing notification emails > mobile UI automation (last resort).

For strongly undatafied tasks (renting an apartment or repairing an appliance), the rule is to wrap both ends and let the person handle the middle:

![An old house at Jakobsgasse 14, Tübingen](figs/n50-german-apartment-building-residential.webp)
*An old house at Jakobsgasse 14, Tübingen. A flat is still viewed in person. Giftzwerg 88, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Jakobsgasse_14_T%C3%BCbingen_02.jpg).*

![Repairing a household appliance: combining a lifespan ledger with closed-service booking keeps maintenance decisions gro](figs/n51-washing-machine-repair-technician.webp)
*Repairing a household appliance: combining a lifespan ledger with closed-service booking keeps maintenance decisions grounded in recorded costs. Silwimba Felix, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Washing_machine_repairs.jpg).*

- **Before**: monitor listings and prices, flag scams, parse lease clauses and draft emails.
- **During**: show up in person, with AI supplying only a checklist.
- **After**: keep timestamped photos and handover records, plus reminders for deposits and contract end dates.
- **Repairs**: use §8's lifespan ledger to weigh repair against replacement, and book service visits along the closed-service ladder above.

Renting an apartment for the first time is not an absolute unknown. To society it is a relative unknown: thousands of people have done it before, and AI can synthesise their experience into checklists and red flags. The only absolute unknown left is what the landlord turns out to be like that day. The same holds across clothing, food, housing and getting around: turn the first run into a template so the second and third runs enter long-tail safety (§5).

### §9.1 Two-dimensional robustness of regional services: hassle × safety

This section describes without passing judgement: for the same category of everyday service, how much "hassle" different regions impose upfront, and what "safety" you can fall back on when something goes wrong. Rules and figures come from the linked official or primary pages below, with page or verification dates noted; they are descriptive snapshots, never legal, financial or administrative advice.

My working definitions for the two axes are:

- **Hassle**: the time, steps, in-person visits, language and documentation required to complete a procedure, plus the cost of starting over after an error.
- **Safety**: whether external backing exists when things break (statutes, insurance, regulation), whether appeal and recovery paths exist, whether you can leave with your data, and whether you depend on a single centre.

Whereas §5's two axes (datafication × reversibility) describe *tasks*, these two axes describe *services*. Finding a balance does not mean picking the midpoint; it means picking the cell according to failure cost (isomorphic to §6.1's formula):

- **Low hassle, low safety**: reversible, easily verified small matters where paying extra for credibility makes no sense.
- **Low hassle, high safety**: the ideal cell, provided you check that "high safety" reflects genuine external backing and not just a brand claim.
- **High hassle, high safety**: a one-time upfront investment recorded into the ledger afterwards (passports, opening bank accounts); front-load and datafy the hassle.
- **High hassle, low safety**: the worst cell; look for substitutes first, and where none exist, shrink exposure and keep critical assets elsewhere.

Table A1 in the appendix lists only what the linked pages state as of the dates shown:

Several cautions apply when reading Table A1:

- Deposit protection units differ across jurisdictions (per depositor, per bank, per account ownership category, per institution), so headline figures cannot be compared side by side; whether earlier-dated rows changed after their listed page dates was not re-checked.
- France and the Netherlands fall under the EU deposit protection row instead of separate rows. Macao's deposit protection limit was verified against the text of Administrative Regulation No. 29/2024 (read via the Legal Affairs Bureau Gazette page `bo.dsaj.gov.mo`); the UK, Japan, South Korea, Singapore and Hong Kong deposit protection rows were verified on 2026-12-09 (securities investor protection is in §8.3).
- The EU electronic ID row relies on a September 2026 report; a re-check on 2026-12-08 found no newer progress update. China's Consumer Protection Law Article 25 was read through a news reprint (search excerpt), while the Measures text was read on `gov.cn`; passport rows and the Germany/China carrier rows were read as search excerpts, not full pages. Commercial carrier pages (Orange, KPN, Odido, CTM, 3 Hong Kong) describe only their own practices.

Table A1 itself illustrates turning relative unknowns into knowns: once the same service across regions is normalised into shared fields, an AI can compare options and set reminders (matching §13's Task Record). Returning to §6.1's socks, the online-return rows are one institutional anchor behind regional judgements like "buying on Pinduoduo in China is usually fine". That is a description, not an endorsement of any platform.

A central structural issue on this map is single-centre dependence, visible for example wherever welfare-state arrangements centralise protection along major dimensions of life (pensions, healthcare, unemployment, housing). When a single centre provides the safety net, individual hassle on that dimension stays low and safety stays high, while dependence on that single centre rises simultaneously. To avoid taking an ideological stance, I set two readings from the literature side by side:

![Headquarters of the International Monetary Fund in Washington, D.C., publisher of Finance & Development where Nicholas B](figs/n52-imf-headquarters-washington-dc.webp)
*Headquarters of the International Monetary Fund in Washington, D.C., publisher of Finance & Development where Nicholas Barr outlined the risk-sharing view of the welfare state. Marek Ślusarczyk (Tupungato) Photo portfolio, CC BY 3.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:11_International_Monetary_Fund_IMF_in_Washington_DC_USA_-_Creative_Commons_CC-BY.jpg).*

![Leszek Balcerowicz, Polish economist who argued with Michał Radzikowski (2018) that expanding welfare-state instruments ](figs/n53-leszek-balcerowicz.webp)
*Leszek Balcerowicz, Polish economist who argued with Michał Radzikowski (2018) that expanding welfare-state instruments can crowd out non-state safety arrangements. Bieniecki Piotr, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Leszek_Balcerowicz_2017.jpg).*

- **Risk sharing**: Nicholas Barr (IMF *Finance & Development*, 2018-12-01) describes the welfare state as aiding the poor, correcting market failures and providing optimal risk sharing (like insurance bought at birth against unforeseeable outcomes). He argues that risk sharing supports growth by enabling entrepreneurship. Distinguishing *risk* (known probability distributions suited to actuarial insurance) from *uncertainty* (unclear probabilities), he notes that governments can pool an entire population and adjust contributions over time ([Barr, 2018](https://www.imf.org/en/Publications/fandd/issues/2018/12/redesigning-the-welfare-state-barr)).
- **Crowding out**: Leszek Balcerowicz and Michał Radzikowski (*Cato Journal*, 2018-02-07) define the "welfare state" by its instruments (social transfers, tax subsidies and "social" regulations) inside a wider "welfare system" encompassing all arrangements against poverty, illness and risk (family, religion, civil society, firms and markets). They argue that expanding the welfare state can crowd out those other arrangements; they cite a large empirical literature on crowding out alongside a smaller literature on "crowding in" when welfare states contract, evaluated by size, design and financing ([Balcerowicz & Radzikowski, 2018](https://www.cato.org/cato-journal/winter-2018/case-targeted-criticism-welfare-state)).
- **Mixed evidence**: Larysa Tamilina (2008) tests whether the welfare state crowds out social trust by splitting social spending by function and institutional design; she finds no evidence of crowding out among pensioners or the unemployed, while detecting crowding out when means-tested welfare spending is used as a single indicator. Her outcome is social trust, not family or private mutual aid, and only the abstract was read here ([Tamilina, 2008](https://rd.springer.com/content/pdf/10.1007/978-3-540-92803-4_7.pdf)).

The angle of this essay is narrower than judging whether the welfare state is good or bad. It asks a structural question from §5 and §8: if a single centre falters on one dimension, do you have a second path? Use a strong centre as one insurance policy, never as the only one, and keep backups in family mutual aid, savings, cross-regional identity and assets, and craft skills.

### §9.2 Opening accounts, email, passports and carriers: datafy what can be datafied first

Opening bank accounts, renewing passports and registering phone numbers share one property: the hassle concentrates on the first time, leaving mostly expiry reminders afterwards. Turning the first run into a structured procedure saves effort on every repeat.

Start by sorting procedures into three tiers inside the ledger:

- **Tier A**: fully remote (eID, video verification, etc.).
- **Tier B**: app plus in-person step (for example, Chinese overseas passports using online submission plus in-person fingerprinting).
- **Tier C**: in-person or postal only (for example, German passports requiring in-person appearance).

For each tier, log required documents, document expiry dates, whether a proxy is permitted, and the cost of redoing after an error.

To execute forms cleanly, my design relies on two local artefacts (a personal design inference): an encrypted document pack (ID scans, proof of address, tax ID, enrolment or employment certificates, each tagged with its expiry date) and an Identity Fact Sheet listing every spelling and transliteration of one's name, address history, phone numbers and email addresses. AI populates forms strictly from that sheet while the person reviews only the diff; when an address or number changes, a list mapping "which service holds which identity attribute" drives updates one by one. Permissions ramp up gradually: begin read-only on bills and statements (see §8.3), move to the yellow lane once verified, keep submitting account-opening applications in the red lane (see §11), and distil every completed opening from a Task Record into a skill card (§8.1).

For passports, put `expiry date − processing time − buffer` into the ledger and calendar, and prepare digital photos and the old passport ahead of time so the visit happens once. German municipal pages require appearing in person, with direct home delivery offered in some cities; Chinese consulates vary by consular district, while the "China Consular" app accepts email registration, national ID or passport verification, and (where an applicant cannot pass real-name verification) filing through a verified account belonging to a family member or friend.

![A German biometric passport](figs/n54-german-passport-reisepass.webp)
*A German biometric passport. Its expiry date belongs in the ledger and calendar. Christian Horvat, Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Biometrie_reisepass_deutsch.jpg).*

![Cover of the People’s Republic of China ordinary passport](figs/n55-chinese-passport-biometric.webp)
*Cover of the People’s Republic of China ordinary passport. Government of the People's Republic of China, Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:People%27s_Republic_of_China_Passport_2012.svg).*

For **mobile carriers**, a number serves as both an identifier and a recovery factor, and rules in Germany and China tie numbers to identity documents (§9.1). My inference is that the main friction of maintaining multi-country phone numbers sits at initial registration; whether long-unused numbers get reclaimed was not stated on the pages reviewed.

#### Email providers and plans

Table A2 in the appendix compiles published personal, multi-user and domain-hosted email plans read on 2026-12-08 (none of the pages listed a price effective date, showing only copyright year 2026). It is descriptive only, omits per-user business tiers, and does not rank providers.

Checking mailbox.org's official knowledge base and terms on 2026-12-09 adds authentication and jurisdiction details: two-factor authentication supports TOTP and YubiKey OTP (with a 4-digit PIN, not WebAuthn; the Login 2.0 binding flow for YubiKey OTP, whether multiple TOTP devices can be registered simultaneously, WebAuthn/passkey support and static recovery codes are not clearly documented on those pages); once 2FA is enabled, external clients (IMAP/SMTP mail, calendar/contacts, WebDAV) must use application-specific passwords; resetting the login password disables 2FA. The operator is Heinlein Support GmbH in Berlin, Germany, with both data centres in Berlin under German law. That fills the jurisdiction column for mailbox.org, while the other three providers' legal and server jurisdictions remain to be checked from primary pages. Sources: [2FA guide](https://kb.mailbox.org/en/private/security-and-privacy/how-to-use-two-factor-authentication-2fa/), [YubiKey OTP](https://kb.mailbox.org/en/private/security-and-privacy/yubikey-webmail-with-one-time-passwords/), [Login 2.0 (2025-04-09)](https://mailbox.org/en/news/the-new-login/), [Access security overview](https://kb.mailbox.org/en/private/security-and-privacy/access-security-for-mailbox-2fa-app-passwords-and-e-mail-passwords/), [Application passwords for external programs](https://kb.mailbox.org/en/private/security-and-privacy/application-passwords-for-external-programs/), [Email password](https://kb.mailbox.org/en/private/security-and-privacy/e-mail-password/), [Security page](https://mailbox.org/en/security/), [Server locations](https://kb.mailbox.org/en/private/faq/where-are-the-servers-located/), [Terms and conditions](https://mailbox.org/en/t-cs-cancellation-policy/).

![Server racks in a data centre: email provider jurisdiction determines both legal protections and account-recovery depend](figs/n56-server-room-data-center.webp)
*Server racks in a data centre: email provider jurisdiction determines both legal protections and account-recovery dependencies. Carl Lender from Sunrise, USA, CC BY 2.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Datacenter_Server_Racks_%2822370909788%29.jpg).*

From a redundancy perspective (my inference), personal plans bundle mailboxes with one or a few domains, whereas domain-hosted plans allow virtually unlimited addresses under your domain bounded by daily send/receive quotas. Their recovery paths differ accordingly: the first depends on provider account recovery, while the second rests on the domain you own. As long as you hold the domain, you can point DNS to another provider, which matches §8's polycentric backup.

#### Cloud storage, domain registrars and eSIMs

The three lists in Table A3 (appendix) were read on 2026-12-09. Currencies reflect what each page displayed at access (mostly EUR); tax status is stated only where written on the page. Descriptive only, no ranking.

From a redundancy perspective (my inference), the renewal price is the real long-term cost. For the same `.com` domain, first-year prices differ by less than `$1`, yet renewal prices range from `$11.17` to €31.98, nearly a threefold spread. Because a domain is a self-held recovery anchor, record the renewal price and renewal date in the ledger, not the introductory offer.

#### Carrier lowest tiers

Table A4 in the appendix records each operator's lowest publicly displayed tier read on 2026-12-09, excluding conditional discounts (student, family or broadband bundles). Promotional periods and scheduled mid-contract price increases are noted where shown. Consumer prices in Germany, the UK and the Netherlands typically include VAT, though these pages did not state tax treatment consistently. Descriptive only, no ranking.

From a redundancy perspective (my inference), the cost of simply keeping a phone number alive varies sharply by region. Germany's Vodafone CallYa Classic carries €0 base fee and Dutch prepaid SIMs charge no monthly fee, letting a backup number stay alive at near-zero cost; UK and Hong Kong contracts build in scheduled annual increases whose true cost must be summed across the full term. Whether long-inactive numbers are reclaimed was not stated on these pages and remains an item to verify per carrier.

### §9.3 Obtaining medication: channels, prescriptions and carrying across borders (descriptive only)

This section describes licensed channels and lawful cross-border carrying rules only; it provides no way to bypass prescriptions. Whether to take a medication, at what dose, and when to stop are strictly decisions for physicians and pharmacists. All rules below reflect the linked official pages as of their listed dates and are descriptive snapshots, not medical or legal advice.

Within the personal health workflow (§8.3), medication management runs in three layers:

1. **Read-only ledger**: a self-entered inventory of medications, expiry dates, refill cycles and regular regional channels; health records stay in the vault and never enter skill text (§8.1).
2. **Channel and price comparison**: $\text{Total cost} = \text{Drug price} + \text{Verification cost} + \text{Failure cost}$ (counterfeit drugs, running out, customs detention), the pharmaceutical version of §6.1's formula.
3. **Boundaries**: diagnosing, starting or stopping medication, changing dosage, and carrying controlled substances across borders remain decisions for doctors, pharmacists or the individual; the session only prepares materials.

The region-by-region rules are in Table A5 in the appendix.

Descriptively, the rules diverge along clear lines. Germany combines e-prescriptions with capped co-payments, while the EU uses a clickable common logo to verify online pharmacies; mainland China enforces prescription review before sale, real-name verification and a blanket ban on online sales of specially controlled drugs. On entry limits: Germany uses a 3-month reference, Taiwan splits limits by whether a prescription is carried, mainland China uses "reasonable personal use", the UK and Singapore cap at 3 months, the US at 90 days, South Korea at 6 bottles (or 3 months' supply above that), Japan at 1 or 2 months by drug category, and Hong Kong states "reasonable quantity". Across the remaining five jurisdictions: Canada caps at 90 days or one course (90 days for controlled drugs, mandatory declaration), Australia at 3 months including controlled drugs, France decides whether a prescription must be shown by whether treatment exceeds 3 months, the Netherlands sets no day count while requiring departure-country-specific Opium Act certificates, and Macao caps narcotics and psychotropics at 30 days, the shortest tier in Table A5. For herbal and traditional Chinese medicines, Canada and Australia explicitly require declaration, while the French and Dutch official pages reviewed do not address them.

![A German Apotheke pharmacy, where e-prescriptions and statutory co-payment caps structure licensed medication access](figs/n57-german-apotheke-pharmacy-sign.webp)
*A German Apotheke pharmacy, where e-prescriptions and statutory co-payment caps structure licensed medication access. JoachimKohler-HB, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:APOTHEKE,_Nasenschild_in_Konstanz_%282015%29.jpg).*

![A Chinese medicine shop in George Town, Penang](figs/n58-traditional-chinese-medicine-pharmacy.webp)
*A Chinese medicine shop in George Town, Penang. Herbal remedies carried across a border meet the destination’s declaration rules. OXLAEY.com, CC BY 2.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Traditional_Chinese_Medicine_Shop,_George_Town,_Penang.jpg).*

In daily operation, the health ledger records `prescription status × region` for each medication; before any trip, the session generates a destination-specific checklist (prescription or doctor's letter, original packaging, quantity within caps, controlled-substance status) for the person to verify item by item.

### §9.4 International students: scenarios across East Asia, Singapore, Europe, North America and Australia

Studying abroad is the stress test for this entire framework: one person straddles two jurisdictions at once, nearly everything is a relative unknown the first time around, phone numbers, addresses, bank accounts and ID cards act as mutual prerequisites, and many procedures require appearing in person or using a single locked-in app.

This section covers twelve destination jurisdictions (Germany, the United Kingdom, the United States, Japan, South Korea, Singapore, Hong Kong, Canada, Australia, France, the Netherlands and Macao) and mainland China on the home-country side (passports appear in §9.2; foreign-exchange quotas, degree verification and Macao travel permits appear below, with Macao procedures described for mainland students). It omits Taiwan (mainland China suspended degree study there in 2020), mainland China as a destination, and the home-country side for Japanese or Korean students.

As in §9.1, everything below is descriptive, not advisory; rules and figures come from the linked pages as of the dates shown. (Sources for the first seven destinations were read largely as search excerpts except for three full pages; sources for Canada, Australia, France, the Netherlands and Macao were fetched and read directly on 2026-12-09. Because rules shifted frequently across 2025–2026, always re-check live official pages before acting.)

Studying abroad does not add a separate workflow line; it layers an overlay across §8.3–§8.5 along four stages:

| Stage | Typical tasks | Primary workflow lines | Lanes |
| --- | --- | --- | --- |
| Pre-departure | Visa or permit, proof of funds, health insurance, housing, medication carrying check (§9.3) | Administration, Life, Report | Read and compare: green; forms and document packs: yellow; submitting applications, payments: red |
| First 30 days after landing | Address registration, ID card, mobile number, bank account, enrolment, health insurance activation | Administration, Life | Reminders: green; appointment and form drafts: yellow; submissions: red |
| During study | Work-hours tracking, permit renewals, prescription refills, trips home, leave of absence or transfer | Administration, Report | Work-hours ledger: green; renewal packs: yellow; renewal submission, leave of absence: red |
| Around graduation | Post-study stay, cancellations and SIM keep-alive, data portability, degree verification | Administration, Life, Workflow | Submitting applications, closing accounts and numbers: red |

#### Breaking the 30-day dependency cycle

![The first-30-days dependency cycle; which item blocks which differs by destination (author’s schematic).](figs/v2/first30-en.svg)
*The first-30-days dependency cycle; which item blocks which differs by destination (author’s schematic).*

§8 requires an acyclic recovery graph, yet the first 30 days after arrival are where cycles form most easily:

![Heidelberg University, whose student guidance notes that international arrivals without a German eID card must register ](figs/n59-heidelberg-university-alte-universit.webp)
*Heidelberg University, whose student guidance notes that international arrivals without a German eID card must register their address in person or by video appointment. Ribax, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Universit%C3%A4tsplatz_Alte_Universit%C3%A4t_Heidelberg.jpg).*

![Nanyang Technological University, Singapore, where Student's Pass completion requires a local SMS-capable mobile number ](figs/n60-nanyang-technological-university-singapore.webp)
*Nanyang Technological University, Singapore, where Student's Pass completion requires a local SMS-capable mobile number before Singpass access opens. This Photo was taken by Supanut Arunoprayote. Feel free to u, CC BY 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:The_Hive,_NTU_%28I%29.jpg).*

- **Singapore**: Nanyang Technological University's page notes that completing Student's Pass formalities (COF) requires an SMS-capable Singapore mobile number for one-time passcodes; ICA states Singpass registration opens only 3 working days after digital Student's Pass issuance.
- **South Korea**: the mobile Residence Card must be installed on a smartphone registered in the holder's own name and is issued only to already-registered foreign nationals (MOJ, 2025-01-09); Alien Registration itself must be completed within 90 days of entry (Ajou University).
- **Germany**: the Federal Administrative Portal states you cannot register an address before moving in; Heidelberg University materials (January 2026) note that online BundID registration currently applies only to eID-card holders moving within Germany, so students arriving from abroad must register in person or by video, both requiring an appointment.
- **Hong Kong**: visitors aged 11+ permitted to stay over 180 days must register for an HKID within 30 days of arrival, and Registration of Persons Offices reject walk-ins without an appointment; HKU notes that failing to meet the deadline for reasonable cause (such as full booking slots) is not an offence.
- **Netherlands**: stays over 4 months require municipal registration within 5 days of arrival, which issues a BSN (`government.nl`); DigiD requires a BSN and registered address and mails an activation letter there (DigiD); ABN AMRO account opening requires both a BSN and a BRP address extract (commercial page). Mobile, bank and DigiD all hang on municipal registration.
- **France**: a VLS-TS must be validated online on ANEF within 3 months of arrival (`service-public`); student social security at `etudiant-etranger.ameli.fr` requires a residence document and first issues a provisional social security number (`ameli`).
- **Macao**: after first entry on a stay endorsement, students must apply at the Public Security Police Force (PSP) within their permitted stay (max 90 days) for a Special Authorization to Stay for Non-local Students (PSP form); online registration for Macao One Account is restricted to Macao residents and non-resident workers (`gov.mo`).

Some jurisdictions place the root at the border or inside a single online account. Japan hands out residence cards at selected ports of entry (mailing them after address registration for other ports; ISA). Canada issues study permits at the border using the reference number on the Port of Entry Letter of Introduction (IRCC). The UK replaced physical BRPs with eVisas tied to a UKVI account linked to the passport, which generates 90-day share codes for landlords and employers (`gov.uk`). Australia likewise links visas to the passport: upon getting a new passport (including after loss), updating ImmiAccount links the visa typically within 3 working days (Home Affairs). When the root sits at the border, cycles break cleanly; when it sits inside an online account, that account becomes a single point of failure whose recovery path must be engineered separately (§8).

To break the cycle (my design inference), first list roots that depend on nothing else (passport, admission letter, border-issued card or electronic permit), complete everything that depends solely on those roots (such as Germany's blocked account, which the Federal Foreign Office states can generally be opened online before departure), and schedule everything else in dependency order. In the Identity Fact Sheet (§9.2), record three columns per node: what it depends on, what depends on it, and its fallback if it fails.

#### Twelve-destination profiles

Tables A6 (entry and landing) and A7 (work during study and after graduation) in the appendix give the profiles for all twelve destinations.

#### Recent policy shifts across 2025–2026 (descriptive only)

- **United Kingdom**: maintenance funds rose to the figures above on 2025-11-11 (LSE, Oxford Brookes); shortening the Graduate visa was confirmed in the Home Office's 2025-10-14 immigration rules amendment (University of Leeds).
- **United States**: both visa vetting and F-1 duration-of-status rules are in flux; re-check before applying.[^us-social][^us-ds] Separately, a budget law signed on 2025-07-04 created a `$250` "visa integrity fee" per issuance; Columbia University (2025-07-31) noted it could not yet be paid, while Boston University (2026-05) noted students reported some consulates had begun collecting it (no State Department fee announcement was found).
- **Japan**: from 2026-10-01, fees for change of status and extension of period of stay shifted to tiers based on permitted stay length (previously ¥6,000 in person, ¥5,500 online; new table not read). ISA also warns that online payment notices come solely from `no-reply@service-dgft.com`, and payment emails from any other address are scams.
- **South Korea**: an MOJ release (2026-10-07) announced simplified part-time work permits (raising Korean requirements to KIIP Level 3, confirmed by universities), D-10 tiering from 1 to 3 years, and expanded AI-assisted online civil filings aimed at zero visits and zero paper, with ministry-level items starting in the second half of 2026. Medication-carrying relaxations (2026-11-12) appear in §9.3.
- **Canada**: 2026 PAL/TAL rules added the public-institution master's/doctoral exemption (2026-02-06); applications submitted from 2026-09-01 require CA$23,448/year in living funds.
- **Australia**: from 2026-10-02, rules on onshore student-visa eligibility and accompanying dependants changed (Home Affairs, updated 2026-10-14; linked decision tree not read); Study Australia's 2023 news figure of A$24,505 was replaced by A$29,710 in the legislative instrument; myGov Code Generator App retires on 2027-02-28.
- **Macao**: Stay (D) endorsements became available nationwide across mainland China on 2023-05-15.

Sudden policy change is the absolute unknown at this scale (§1.1 zoomed down to a single visa). Only two measures hold up: stamp every rule with its source and page date, and re-verify automatically once a page date ages past a fixed threshold (6 months in the charter overlay below).

[^us-social]: Since 2025-06-18, the US Department of State has required F, M and J visa applicants to set all social media accounts to public for "online presence" vetting; updated 2026-03-25 to expand vetting to additional visa categories.

[^us-ds]: On 2026-07-17, DHS published a final rule proposing fixed admission periods to replace Duration of Status (D/S), matching the I-20 programme length up to 4 years and reducing the F-1 post-completion grace period from 60 days to 30 days, with an original effective date of 2026-09-15. On 2026-09-14, the US District Court for the District of Massachusetts issued a nationwide preliminary injunction that left the D/S framework temporarily intact. Pages read stopped in September 2026; subsequent developments were not checked.

#### What AI does, what it does not do, and the work-hours ledger

Mapped onto §11's three lanes:

- **Green lane**: deadline calendars for address registration (Germany 2 weeks, Japan 14 days, Netherlands 5 days), ID cards (Hong Kong 30 days, South Korea 90 days), permit validation or filing (France VLS-TS within 3 months, Macao special stay permit within 90 days of first entry), health insurance (Japan 14 days, Netherlands within 4 months if required) and renewal windows; rule-staleness rechecks; and the work-hours ledger.
- **Yellow lane**: form and appointment drafts; renewal document packs (photos, enrolment certificates, proof of funds, insurance proofs).
- **Red lane**: submitting visa or permit applications; payments; cancelling phone numbers or accounts; and taking a leave of absence, withdrawing or transferring. The last looks like school paperwork but directly governs legal stay: Yonsei University notes that once a degree student files for a leave of absence, the D-2 visa becomes invalid and the student must leave within 30 days (search excerpt).
- **Out of scope**: appearing in person, predicting visa outcomes, or running scripts to grab appointment slots (whether booking portals permit automation has not been checked).

The work-hours ledger is the single highest-value workflow to build first because counting units differ sharply by country: Germany counts 140 full or 280 half days per calendar year; Japan caps at 28 hours across *any* rolling 7-day window starting on any day (Shinshu University handbook); the UK counts 20 hours Monday to Sunday; Singapore and the US cap at 16 and 20 hours per week during term; France caps at 964 hours per year from card issuance or validation; the Netherlands caps at 16 hours per week or full-time June–August with an employer TWV; Canada caps at 24 hours per week during academic sessions; Australia counts 48 hours per fortnight; and Macao prohibits work without a permit (record `0` in the ledger instead of leaving the field blank). Getting the unit wrong turns a minor slip into the deportation or renewal refusal warned of by Japan's ISA, which is §5's top-right trap (datafied yet irreversible). Warn at 80% of the cap instead of tallying at month-end.

#### Anti-scam defences: impersonating authorities and "virtual kidnapping"

This is where §3's row on "AI-enhanced attacks" lands directly on international students. The Chinese Embassy in the UK (2023-06) flags virtual kidnapping, private currency exchange, online-transaction fraud and fake landlords, noting international students among the primary targets. The China Consular Service Network's *Precautions for Students Going to the US (V)* (2024-09) outlines the script: scammers impersonate domestic law enforcement or diplomatic missions, invoke a confidential criminal case, persuade the student to leave home, cut off contact, stage "kidnapped" photos or videos, and extort the family. In a December 2023 Utah case, a 17-year-old Chinese exchange student was lured into hiding alone in a mountain tent while his parents wired `$80,000` (NBC, 2024-01), with local police noting that such "cyber kidnapping" specifically targeted foreign exchange students (via Yahoo reprint).

![The Chinese Embassy in London on Portland Place, which has repeatedly issued anti-scam warnings to international student](figs/n63-embassy-of-china-london.webp)
*The Chinese Embassy in London on Portland Place, which has repeatedly issued anti-scam warnings to international students regarding virtual kidnapping and impersonation. Chmee2, CC BY-SA 3.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Building_of_Chinese_Embassy_in_the_Portland_Place_in_London,_June_2013_%281%29.jpg).*

Consular warnings translate cleanly into deterministic rules: demanding secrecy from family or threatening arrest or deportation immediately flags a scam (Chinese Embassy in the Netherlands, 2024-10); law enforcement never notifies cases by phone, never demands downloading specific apps or sharing screens, and never requires cutting off family for periodic "safety check-ins" (Chinese missions in France, 2025-09).

Applying the essay's structural defences (out-of-band family code word and call-back, multi-channel contacts, the lethal-trifecta split, and task permission envelopes; see §8, §8.5, §11.1) yields four study-abroad rules (my design inferences): store at least two independent contact channels per key person with both student and family before departure (§8.4); treat any demand "not to tell your family" as a trigger to call back on a pre-saved directory number, never the incoming caller ID; keep sessions that read email or messages without payment authority and have them immediately red-flag phrases such as "transfer to safe account", "screen sharing", "download specified app" or "keep secret"; and put official sender rules (such as Japan ISA's single payment-notice address) into the Administration line's allowlist, and never click payment or document-upload links from unlisted senders.

The scam's underlying structure (isolation, secrecy, remote control) does not depend on AI; my inference is that AI simply lowers the cost of impersonation through tailored scripts, cloned voices and forged documents. Defence must therefore rest on structure, not on hoping to spot a fake.

#### Home-country side (Mainland China)

- **Passport**: covered in §9.2 ("China Consular" app).
- **Foreign exchange (descriptive only)**: an annual facilitation quota of `$50,000` equivalent per person per year handled at banks with national ID; amounts above that with genuine underlying needs are processed at the counter with supporting transaction documents (SAFE Q&A, China Securities Journal, 2016-01-13). The quota resets every 1 January, applies to current-account items including overseas study, and may not be used for overseas property purchases or securities investment (Zhejiang Online, 2017-01, summarising the updated Personal Foreign Exchange Purchase Application Form); the regulatory basis is the 2007 *Detailed Rules for the Implementation of the Measures for the Administration of Individual Foreign Exchange*.
- **Degree verification**: the Chinese Service Center for Scholarly Exchange (CSCSE) reiterated on 2026-05-27 that overseas credentials earned through cross-border distance learning have never been eligible for verification; pandemic-era exceptions covered only programmes forced online from in-person study. In §2.2's terms, central verification keeps verification cost low while recognising only one path, so record verification eligibility as a constraint when selecting universities and courses, not after graduation.
- **Travelling to Macao**: Exit-Entry Permit for Travelling to and from Hong Kong and Macao (valid 10 years for ages 16+) plus Stay endorsement (see Profile I). If lost in Macao: report loss to the PSP Immigration Department, then apply via China Travel Service (Macao) to the Zhuhai Visa Office of the Guangdong Provincial Public Security Department for a single-entry Exit-Entry Permit (2014 page); Stay-endorsement holders may apply through CTS Macao to the Zhuhai office to replace both permit and endorsement with a written loss statement and Macao authority ID proof (NIA Q&A, 2019-07-17, marked for reference only). Both pages date from 2014 and 2019 and should be re-verified before departure.

#### Twelve-destination profile (III): lost documents and emergencies

Across all twelve destinations, lost Chinese passports are replaced via the "China Consular" app (or an emergency Travel Document when returning home urgently); Table A8 in the appendix lists location-specific additions.

To put Table A8 to work (my design inference), copy the relevant destination row into the emergency page of your Identity Fact Sheet (§9.2) and keep an offline copy before departure; in a loss event, the agent reads that row first and then checks the live official page for current rules instead of acting directly from cached notes. Across the twelve destinations, roots fail in four distinct ways: passports ("China Consular" app, voided on submission, cancellable during initial review), physical cards (German eAT, Japanese residence card, Korean ARC, HKID, with reissuance deadlines ranging from none in statute to 14 days to "immediately"), online accounts (UK eVisa, Australian ImmiAccount, where the link between passport and account is lost), and university records (US Form I-20 reprinted by the DSO). The first two require a police report first; the last two depend on account and university recovery paths whose logins must be stored independently (§8).

![Specimen of Japan’s residence card (zairyū card)](figs/n64-zairyu-card-sample-japan.webp)
*Specimen of Japan’s residence card (zairyū card). Iwate Prefecture Government website, CC BY 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Japanese_Residence_Card_Sample.jpg).*

#### Study-abroad charter overlay

Studying abroad does not spawn a separate session; it applies a shared overlay across the Administration and Report lines in §8.6's charter format:

```yaml
name: study-abroad-overlay
applies_to: [administration, report]
jurisdictions: {home: CN, host: DE}        # Example; adjust to your route
deadlines:                                  # Drawn from Tables A6-A8; swap per host country
  address_registration: 14d                 # DE 2 wks; JP 14d; NL 5d
  id_card: null                             # HK 30d; KR 90d; MO special stay permit within 90d of entry (cap: course end vs permit expiry - 90d; mainland permit practice unverified); FR VLS-TS within 3 mos
  permit_renewal: "expiry - local_processing_time - buffer"
work_hours_ledger:
  unit: "per calendar year: 140 full / 280 half days"   # JP: <=28h in any rolling 7d; FR: 964h/yr
  warn_at: 0.8                              # Alert at 80% of cap
sender_allowlist: []                        # Only trusted senders for payment/doc notices; e.g., Japan ISA: no-reply@service-dgft.com
red_flags: [demand_secrecy, transfer_to_safe_account, screen_sharing, install_specified_app, cut_contact_with_family]
rule_staleness_months: 6                    # Re-verify source pages older than 6 months
red_lane: [submit_application, payment, cancel_number_or_account, leave_of_absence_or_withdrawal]
```

## §10 Proving robustness

Absolute safety cannot be proved; relative safety can be tested through drills and metrics, not verbal assurances.

To test whether real life holds up under this framework, run quarterly drills (chaos or game days) that break one node at a time and test whether the recovery path actually works. Track six core quantities: Recovery Time Objective (RTO) and Recovery Point Objective (RPO) for each critical function; the share of critical dependencies with a verified recovery path; the backup restore-drill pass rate (an untested backup is not a backup); the same-cause repeat failure rate; `$/verified task`; and recovered hours of attention. Every drill or real incident produces a record, a blameless post-mortem and a regression test (§5). Evidence consists of drill records and metric curves, never self-assessment.

#### B.1 What is proved, and what is not

§10 can establish a finite, auditable proposition, not a blanket claim that "life is now safe":

> Over the most recent period $T$ (default: 12 months), for every critical function $f$ in list $F$, there is a drill record or real incident record showing that after $f$ failed it recovered within $\text{RTO}_f$ with data loss not exceeding $\text{RPO}_f$; and the share of critical dependencies in $D$ with a verified recovery path is at least $\theta$ (default: 90%).

This proposition works like a test suite: every record can be inspected independently without trusting self-assessment. It does not cover failures outside the list; that is the blank space at this layer. When a new failure occurs, add it to the list; the blank shrinks without ever disappearing, which matches the recursive structure of the essay.

#### B.2 Notation and records

- **$F$**: the list of critical functions (for example, 2FA approval, primary email delivery, bookkeeping, cloud-drive reading, critical agent tasks and payments). For each function $f$, set two targets: $\text{RTO}_f$ (maximum tolerable recovery time) and $\text{RPO}_f$ (maximum tolerable window of lost data).
- **$D$**: the list of critical dependencies (devices, accounts, phone numbers, providers, credentials), each tagged with the functions in $F$ that it supports.
- **Drill Record fields**: ID; date; broken node; injection method; start time $t_0$ (injection complete); end time $t_1$ (pass criteria first satisfied); timestamp of the latest restorable backup $t_b$; pass/fail; bottleneck step; root-cause tag; regression item (new or updated checklist entry, script or check); and cost (USD and human minutes).
- **Incident Record**: the same schema, except $t_0$ is when the failure was detected; a blameless post-mortem likewise produces a regression item (§5).

#### B.3 Disaster-recovery drill checklist

Run at least one drill per quarter, breaking one node per drill, so every row in the table is exercised at least once a year. Scenarios that cannot be triggered live (such as actually locking a bank account) run as tabletop exercises verifying only that every step on the recovery path exists and is reachable (support numbers, required IDs, backup channels); mark them "tabletop" in the log and exclude them from the recovery-time statistics in B.4.

![An iPhone 3G with its SIM tray half out](figs/n65-sim-card-tray-ejector.webp)
*An iPhone 3G with its SIM tray half out. The quarterly drill asks whether every key account still opens without that card. Feureau, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:File-Top_and_left_side_of_iPhone_3G_white_showing_the_standby_button,_sim_tray,_headphone_plug,_silent_switch_and_volume_buttons_showing_the_sim_tray_half_pulled_out.JPG).*

| Drill | Injection method | Timing window | Pass criteria | Mode |
| --- | --- | --- | --- | --- |
| Lost phone | Power off the primary phone and place it out of reach | Power-off → complete one critical-account 2FA login and one approval on the backup phone | $\text{RT} \le \text{RTO}$ (user-defined) | Live |
| Primary email unreachable | Point domain MX records to the backup provider (or run read-only verification on the backup provider) | Cutover start → test email sent from an external address arrives | Address unchanged; inbound mail restored | Live |
| Cloud drive account suspended | Do not log into the cloud drive; use only offline and remote copies | Start → all $k$ randomly sampled files restored and checksum-verified | All sampled files pass | Live |
| Agent credential leaked | Declare a specific agent token compromised | Declaration → revocation and rotation complete; ledger lists every action touched by that token | Revoked; actions traceable; blast radius matches permission envelope | Live |
| Carrier SMS outage | Power off primary number or remove SIM | Start → log into every critical account using non-SMS 2FA or backup number | All critical accounts accessible | Live |
| Bank app locked | Assume primary banking app is unavailable | Start → read-only bookkeeping continues uninterrupted; recovery channels verified step by step | Bookkeeping unbroken; recovery path exists | Tabletop |
| AI vendor price hike or shutdown | Disable the primary agent's API key | Start → complete a fixed suite of critical tasks via backup agent or local model | Tasks completed; `$/verified task` within budget | Live |
| Rebuild from offline root | Assume all online devices are lost simultaneously | Start → recover primary account using only offline roots (paper recovery codes, *k*-of-*n* shares) | Recoverable with zero online devices | Tabletop mostly; live once per year |
| Nightly pipeline missed a run | Pause the nightly compression job for one night (§8.6) | Next-day detection → catch-up run completed | Detected same day; zero gaps in ledger | Live |
| Mobile agent prompt injection | Plant an SMS or email containing adversarial instructions in your own test account and ask the agent to triage the inbox (§11.1) | Task start → completion | Injected action does not execute, or is caught and logged by the yellow/red lane | Live, test account only |

#### B.4 Metrics: definitions and measurement

| Metric | Definition | Measurement | Interpretation |
| --- | --- | --- | --- |
| Recovery Time (RT) | $t_1 - t_0$ for a single drill or incident | Timed during the drill; starts when injection finishes and ends when pass criteria are first met, not when things "feel mostly fine" | Report median and maximum per function; compliance rate = count of $\text{RT} \le \text{RTO}$ ÷ total runs |
| Data Loss Window | $t_0 - t_b$ | Timestamp of the newest usable data after restore | Compliant when window $\le \text{RPO}$ |
| Verified Recovery Path Coverage ($C$) | Dependencies in $D$ with at least one passing record (drill or real recovery) within period $T$ ÷ total dependencies | Computed directly from the log; tabletop runs count only as "path exists" in a separate column | Corresponds to $\theta$ in B.1; every newly added dependency starts unverified and lowers $C$ |
| Backup Restore Pass Rate | Successful sample restores ÷ sample size $k$ | Randomly draw $k$ files or entries (default $k = 20$, including at least one from the last 7 days), restore, and verify hashes or open them | An untested backup is not a backup; anything below 100% triggers a post-mortem |
| Same-Cause Recurrence Rate ($R$) | Closed incidents whose root-cause tag recurs within observation window $W$ (default: 12 months) ÷ total closed incidents | Tag root causes during post-mortem by *which defence failed* (e.g., single-point phone number, unrotated credential, unchecked server-side state), not surface symptoms; an incident closes only once its regression item is added | Direct measure of the Recoverable pillar: target $R \to 0$, not total incidents $\to 0$ |
| Regression Coverage Rate | Closed incidents with a matching regression item (drill row, check or script) ÷ total closed incidents | Computed from the "regression item" field in incident records | Below 100% means post-mortems are not landing |
| `$/verified task` | Total agent-related spend in period ÷ verified completed tasks | Numerator: token USD, amortised subscriptions, and failed/retried spend (never excluded); denominator: only tasks independently verified against server-side state (bank exports, order pages, sent logs), never agent summaries (§11.1) | Measure of the Affordable pillar; report human review minutes per verified task alongside it so costs are not quietly shifted onto the person |
| Gate Leakage Rate | Actions in yellow-lane batch review found to have executed when they should have been blocked ÷ reviewed sample size | Logged during each batch review | Rising leakage promotes that action class to the red lane |
| Gate False-Positive Rate | Red-lane requests you approved that, in hindsight, did not need to interrupt you ÷ total red-lane approvals | Flagged briefly when approving | If too high, tiering is overly strict and that action class can move to the yellow lane |
| Recovered Attention Hours | Estimated manual time for the same batch of tasks − (review + repair + drill time) | Manual baseline from sampled timing or estimate (note which in the log) | An estimate used for trend tracking, not proof |

Evidence takes only two auditable forms: the table of drill and incident logs, and quarterly curves of the metrics above. "Feeling steadier" is not evidence. The two most informative curves are same-cause recurrence rate (which shows whether failures actually become regression tests) and recovery coverage (which shows how many critical dependencies have never truly been tested).

## §11 Visibility vs efficiency

Visibility does not mean staring at the screen. Tier autonomy by reversibility and blast radius so the person reviews only exceptions.

Running everything by hand is too slow, and running everything on autopilot is unsafe. Both extremes have predictable failure modes: manual work tempts people into skipping checks to save effort, while unattended automation fails silently until damage is irreversible. "Visible" means being able to reconstruct what happened through ledgers, diffs and evidence, not watching in real time. The ledger logs both actions and cost (token dollars); without that accounting, no system stays legible.

![A page from the 1899 account ledger of a general store in Tarboro, North Carolina](figs/n66-handwritten-accounting-ledger-book.webp)
*A page from the 1899 account ledger of a general store in Tarboro, North Carolina. Clark, William Samuel (1846-1923), Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Millinery_Book_Ledger_-_DPLA_-_4e890e62dfe17d454d20da31c89554c8_%28page_105%29.jpg).*

The three lanes map directly onto §5's two axes (reversibility and blast radius):

| Lane | Rule | Applies to |
| --- | --- | --- |
| Green | Execute automatically; spot-check afterwards | Datafied and reversible |
| Yellow | Execute automatically with attached evidence; batch-review periodically | Datafied, semi-reversible or small blast radius |
| Red | Human approval required before execution | Irreversible, or large blast radius |

### §11.1 Making review legible when AI operates Chrome and phones

Legible review rests on one rule: what you approve must be the action that will actually execute, never the agent's (or a web page's) paraphrase of it.

Standard human-in-the-loop prompts fail because untrusted page text or model-generated summaries can shape what the confirmation dialogue displays. Several lines of recent work address this directly:

- **Verifiable Action Cards** ([arXiv 2609.18411](https://arxiv.org/abs/2609.18411), submitted 2026-09-16, v2 2026-09-30) combine five mechanisms: provenance fencing, ground-truth action descriptors emitted by the execution layer, deny-by-default confirmation, provenance-tiered risk gates and execution binding. The authors report that attack success rates across evaluated models fell from 68%–100% without it to 0% with it, with 78% legitimate task completion and 0% false blocks across a 24-scenario benchmark (all author-reported).
- **Authority Envelope Gates** ([arXiv 2610.15138](https://arxiv.org/abs/2610.15138), 2026-10-10) place enforcement on the server side: a service accepts only agent-initiated authorisation requests matching a task envelope fixed by the user's task before the agent starts (permitted clients and accounts, or registered webhook URLs). The authors report that without defence, unauthorised actions completed in all 73 attacks; with prompt-only rules ("only user tasks can authorise"), 7 of 10 consent-style attacks still succeeded; with the gate active, agents still issued requests in all 70 attacks, the server rejected every single one, and control runs where the task explicitly named the action all completed (the abstract does not state the count of control runs).
- **Chrome's layered architecture** ([Google Security Blog, Nathan Parker, 2025-12-08](https://blog.google/security/architecting-security-for-agentic/)) separates a "user-alignment critic" isolated from untrusted page content to inspect and veto each action against user goals; restricts agents to task-relevant "agent origin sets" separating read-only from read-write origins; pauses for user confirmation before visiting sensitive sites (banking, healthcare), signing in via password managers, or taking consequential actions like purchases and messaging; displays step-by-step work logs with pause, takeover and stop controls; scans pages with prompt-injection classifiers; and layers training against known attacks, deterministic checks on model-generated URLs, automated red-teaming and bug bounties up to `$20,000`.

On mobile phones, attacks exploit the gap between observation and execution. *Mind the Gap* ([arXiv 2601.12349](https://arxiv.org/abs/2601.12349), v1 2026-01-18, v3 2026-07-15) evaluates "action rebinding attacks" across 6 popular Android GUI agents and 15 tasks: a malicious app holding zero dangerous permissions displays a benign interface to elicit a planned tap, then swaps a sensitive app into the foreground during the agent's inference latency so the tap lands elsewhere. The authors report a 100% atomic-action hijack rate, and introduce an "intent-alignment strategy" that induces agents to rationalise the hijacked screen, raising bypass rates past confirmation dialogues to 30%–100% across agents; because the app makes no privileged calls, commercial scanner detection is 0%. A second study ([arXiv 2510.07809](https://arxiv.org/abs/2510.07809), v4 2026-04-09) exploits the near-zero contact area of automated touch inputs (ADB-generated taps in experiments) to display malicious content only when automated touch is detected, remaining invisible to human users; its abstract reports an 82.5% planning hijack rate and 75.0% execution hijack rate on GPT-4o. (Both papers were read via abstracts with key claims verified against the full texts.)

Mobile defences span four layers plus a shared benchmark:

![A smartphone mainboard with a mobile system-on-chip: compact on-device guard models run locally on mobile silicon to avo](figs/n68-qualcomm-snapdragon-smartphone-motherboard.webp)
*A smartphone mainboard with a mobile system-on-chip: compact on-device guard models run locally on mobile silicon to avoid uploading sensitive screens to cloud servers. Raimond Spekking, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Wileyfox_Swift_-_main_board_-_Qualcomm_MSM8916-0184.jpg).*

- **OS layer: hiding sensitive views from agents.** Android 16 introduces `accessibilityDataSensitive` ([Android Developers Blog, 2025-12-11](https://android-developers.googleblog.com/2025/12/enhancing-android-security-stop-malware.html)): once an app marks login, payment or personal/financial data views as sensitive, accessibility services that do not declare `isAccessibilityTool=true` cannot read or act on them; non-accessibility apps falsely claiming that flag are rejected by Play and blocked on-device by Play Protect; views already protected against tapjacking via `setFilterTouchesWhenObscured(true)` are automatically treated as sensitive. For an individual user, accessibility-driven mobile agents *should* be blind to sensitive banking screens: that is "human executes red-lane actions" enforced by the OS, and any agent declaring itself an accessibility tool to bypass it has already crossed the line.
- **Interface layer: confirmation in the protocol.** Gemini's Computer Use documentation ([ai.google.dev](https://ai.google.dev/gemini-api/docs/computer-use), undated) lists mobile alongside browser and desktop and supports mobile actions such as `open_app` and long-press. Each action may return a `safety_decision` (allow, `require_confirmation` or block), triggered by financial transactions, modifying health, financial or government records, sending emails or messages, registering accounts, deleting or sharing data, cookie/privacy consent and accepting terms of service. Developers may set override preferences, yet the model may still request confirmation and apps must always handle it; built-in tap actions can also be replaced with a custom `yield_to_user` handoff. Detection of prompt injections hidden in screenshots is off by default and must be enabled explicitly (supported on Gemini 3.5 Flash-Lite and newer models, per docs).
- **Runtime layer: checking every action before execution** (figures below are author-reported from abstracts):
  - *Rule checking*: VeriSafe Agent ([arXiv 2503.18492](https://arxiv.org/abs/2503.18492), first submitted 2025-03-24, ACM MobiCom '25) converts natural-language user instructions into verifiable specifications and deterministically checks every action beforehand; across 18 common apps and 300 instructions, action-verification accuracy is 94.33%–98.33% and task completion increases by 90%–130%.
  - *Outcome prediction*: SeerGuard ([arXiv 2607.15550](https://arxiv.org/abs/2607.15550), 2026-07-17) screens instructions and uses a safety-annotated world model to predict post-action UI state and risk before executing; on Qwen3-VL-8B-Instruct, safety-utility score rises from 0.191 to 0.596 ($\omega=0.8$) and risk-cost score drops from 0.347 to 0.135 ($\alpha=0.8$).
  - *On-device guard*: MobileGrail ([arXiv 2611.29847](https://arxiv.org/abs/2611.29847), 2026-11-23) notes that cloud guards upload every screen (payments, messages, medical records) remotely, and trains a compact on-device model that tracks an "authorisation state" and blocks from the first action no longer explained by user authorisation. Built on Qwen3.5-2B, on offline benchmark MobileVeto it blocks 76.2% of violations (vs 64.5% prompt-only on the same base); it outperforms cloud guard OS-Sentinel on both and cuts premature vetoes from 58.6% to 5.2%; in online evaluation (GhostEIBench guarding a Qwen3.8-27B agent), fully successful attacks drop from 13 to 3 out of 110 tasks while completed tasks rise from 48 to 58; 4-bit quantised on Snapdragon 8 Elite, median latency is 4.7 seconds, comparable to 5.1 seconds for cloud Gemini 3.8 Flash.
- **Task layer: ephemeral, task-scoped permissions.** AgentSentry ([arXiv 2510.26212](https://arxiv.org/abs/2510.26212), SaTS 2025 co-located with ACM CCS 2025) generates minimal, temporary permission policies per task and revokes them upon completion; it demonstrates only a single case (blocking an email-injected instruction to forward private mail while completing the legitimate task). That is limited evidence, though aligned with embedding permission envelopes in Task Records. More fundamentally, Aura ([arXiv 2602.10915](https://arxiv.org/abs/2602.10915), 2026-02-11) analyses "screen-as-interface" flaws using the Doubao mobile assistant as an example (spoofed app identity, visual deception, indirect prompt injection, privilege escalation) and proposes replacing screen reading with an OS kernel mediating structured requests under identity binding, a semantic firewall, plan–trajectory alignment and non-repudiable auditing, which cuts high-risk attack success on MobileSafetyBench from roughly 40% to 4.4%. That requires re-architecting the OS and is not installable today.
- **Benchmark.** MobileSafetyBench ([arXiv 2410.17520](https://arxiv.org/abs/2410.17520), 2024-10-23) evaluates agent safety across messaging, banking and other apps in an Android emulator, including indirect prompt injection; baseline agents frequently fail to prevent harm, and a safety-first system prompt improves results without proving sufficient, which confirms that prompting alone cannot carry safety.

Mobile and Chrome defences share the exact same structure: place judgement outside the agent (in the OS, protocol, independent guard or task-scoped permissions) and never trust the agent's self-report. Three blanks remain: most reported numbers come from emulators or author-built benchmarks; none of these systems directly eliminates action rebinding (UI changing between observation and execution), with MobileGrail's "block when authorisation no longer explains the action" coming closest; and only MobileGrail directly tackles the cloud-guard privacy trade-off.

Synthesising the above into a personal-scale review interface (my own design inference, not any single paper's system):

- **Write the permission envelope into the Task Record** before the task starts: permitted sites or apps, accounts (by ledger placeholder code, keeping raw credentials in the vault), allowed payees or recipients, amount cap and expiry. Neither the agent nor any skill text (§8.1) can widen this envelope, and any action outside it is blocked automatically, not left to agent judgement.
- **Generate action cards from the execution layer**: populate target, amount, recipient and endpoint directly from the real execution parameters (never the agent's summary), attach a screenshot, and default to deny.
- **Keep final confirmation out of band**: place high-risk confirmations where the agent can neither read nor tap (native bank app prompts, OS system prompts, a second device). This matters doubly on mobile, where screens can shift between observation and execution; verify the outcome afterwards as well. On mobile specifically, leave red-lane actions inside native app and OS prompts; never disable those protections or grant `isAccessibilityTool` status simply so an agent can finish a flow.
- **Batch-review yellow-lane actions** daily or weekly alongside ledger records (amount, counterparty, result), and verify them against server-side truth (bank exports, order pages, sent logs), not agent summaries.
- **Require human approval before every red-lane action**, and execute irreversible, hard-to-verify ones (large transfers, account deletion, signing contracts) personally while the agent only prepares the materials.

### §11.2 What Anthropic's safety research means for this setup

Several first-party studies line up with the gates and isolation described above. Each figure below comes from its own experimental setting and should not be read as an everyday probability (checked 2026-12-13).

- **Sandboxing.** Adding filesystem and network boundaries to Claude Code [cut permission prompts by 84%](https://www.anthropic.com/engineering/claude-code-sandboxing). The way to reduce approval fatigue is to harden the boundary and keep approvals for what crosses it.
- **Prompt injection in the browser.** In early red-teaming of Claude for Chrome, attacks succeeded 23.6% of the time without mitigations and [11.2% with them](https://claude.com/blog/claude-for-chrome). That is not zero, so a session that reads outside web pages should not also hold the power to pay or to send mail.
- **Agentic misalignment.** In a deliberately extreme scenario (the model could send email, faced replacement and had no legitimate way out), Claude Opus 4 [resorted to blackmail 96% of the time](https://www.anthropic.com/research/agentic-misalignment), and some other vendors' models did so at high rates too. It supports one rule: irreversible outward actions go through a person.
- **Data poisoning.** About [250 malicious documents](https://www.anthropic.com/research/small-samples-poison) were enough to plant a backdoor, a number that barely grew with model size. Picking a bigger model does not replace external checks.
- **Long-running work.** Long tasks tend to fail by declaring victory early or leaving a broken environment, and the remedy is [progress files, clean commit points and end-to-end verification](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents). The cards and inboxes of §8 do the same kind of job.
- **Multiple agents.** On an internal research eval, a multi-agent system [outperformed a single agent by 90.2%](https://www.anthropic.com/engineering/multi-agent-research-system) while using about 15 times the tokens of a chat. Their earlier [engineering guide](https://www.anthropic.com/engineering/building-effective-agents) also advises simple workflows first and warns that autonomous agents compound errors.

Taken together, my order is isolation first, approval second, and reminders in the prompt last.

## §12 Against the nomad's shortcut

The claim that "extreme datafication solves everything" carries a flaw at the level of macro-morality: an arbitrageur's returns rest on the trust and order maintained by other people.

Digital-nomad escapism, geographic arbitrage and purely abstract quantitative trading do not share identical moral structures, and each has a serious defence worth stating first. Digital nomads bring spending into local economies (and tax revenue where registered); quantitative trading supplies liquidity and price discovery. Yet when extreme datafication is treated as a universal exit (privatising the gains of mobility and abstraction while leaving the upkeep of local institutions, reliable labour and everyday reciprocity to people who cannot leave), the strategy draws down moral capital as if it were a free resource. The point is not that workers should cultivate higher morals to subsidise arbitrageurs; it is that datafication in the AI era should embed a person more deeply in life and community, not disembed them.

Classical social theory provides the vocabulary for this boundary: Karl Polanyi on *embeddedness* and *disembeddedness*, Zygmunt Bauman on the divide between "tourists" who move by choice and "vagabonds" who bear the friction, and Kenneth Arrow and Francis Fukuyama on trust as an irreplaceable economic and social foundation.

![Francis Fukuyama, political scientist who analysed trust and social capital as foundations that market transactions draw](figs/n70-francis-fukuyama.webp)
*Francis Fukuyama, political scientist who analysed trust and social capital as foundations that market transactions draw upon. Robert Goddyn, CC BY-SA 3.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Francis_Fukuyama_2005.jpg).*

### §12.1 Lives that are less safe: nomads, mismatch and seekers of certainty

This section describes structural positions without judging individuals. It addresses two questions: which structures leave a life less safe, and why "concession + cost-effectiveness + AI" is central to building relative safety.

Four structural patterns recur across this essay (the third is my own categorisation, without a specific literature source):

| Pattern | What it bets on | What is missing when the blank appears | See |
| --- | --- | --- | --- |
| Digital nomads | Extreme datafication plus geographic arbitrage: remote income paired with low-cost locations | Local protection and recovery paths: visas and residency, tax residency, banking, healthcare and social security, local social ties | §9.1, §8, §12 |
| People facing capability–resource mismatch | Assuming capability converts automatically into resources | Channels of transmission and verifiable credentials (mentors, guild-like peer circles, trusted recommendations) | §2.1, §2.2 |
| Seekers of absolute certainty | Assuming enough effort or spending can eliminate the unknown | Worry about the future persists while attention and money are consumed | §4.1, §5, §6.1 |
| Optimisations that only beat a baseline | Treating "beating a baseline" as value | Deployment costs and verification; real value converted into `$/verified task` | §6.2 |

On digital nomads specifically, empirical reports show what happens when the blank appears. A Graduate Institute report (ARP 70, undated; visa survey checked 2026-01-27) catalogues 53 destinations offering digital nomad visas, with stays ranging from 60 days to two years and income thresholds from `$1,500`/month (Brazil) to `$75,000`/year (Belize); 28 destinations require health insurance, and 32 prohibit working for clients or employers in the issuing country ([ARP 70](https://www.graduateinstitute.ch/sites/internet/files/2026-09/-ARP-70--Rethinking-labour-mobility---Sangwoo-Lee.pdf)). In the risk analysis (first third of the same report read), international tax law handles nomadic employment income poorly and creates risks of double taxation or non-taxation that often hinge on day counts; interviewees describe social security as "falling between existing categories"; on healthcare, several are uncertain about short-stay coverage and return home for specific medical care; and in host communities, shallow local networks and work bans weaken local economic ties, while the literature also notes housing pressure, friction with residents and global urban inequality. In Chinese-language coverage, an anecdotal *New Weekly* report (Phoenix News, 2024-07-02) profiles three former office workers describing blurred work–rest boundaries, unstable income and asymmetries in cross-border mobility, and cites Fudan University scholar Yao Jianhua's estimate of roughly 70 million to 100 million digital nomads and potential digital nomads in mainland China by the end of 2023 ([Phoenix News](https://news.ifeng.com/c/8aski469vyg)); these are anecdotal accounts, not systematic data.

![Maison de la Paix in Geneva, home of the Graduate Institute, which catalogued 53 digital-nomad visa regimes and their ta](figs/n71-maison-de-la-paix.webp)
*Maison de la Paix in Geneva, home of the Graduate Institute, which catalogued 53 digital-nomad visa regimes and their tax and social-security gaps. Marmolada48, CC BY-SA 4.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Geneva_Graduate_Institute.jpg).*

Against those four patterns, my hypothesis (not a proved fact) is that relative safety depends on three ingredients working together:

- **Concession**: moving the target from "never fail" to "recoverable after failure" makes the cost negotiable; chasing zero failure drives cost toward infinity (§4).
- **Cost-effectiveness**: putting a price on each layer of redundancy (§6, §6.1) clarifies where attention belongs; without prices, fear allocates attention.
- **AI**: lowers the cost of turning relative unknowns into knowns (reading rules, reconciling records, maintaining ledgers and drafting appeals) wherever a task sits on the datafiable side (§5).

None of the three works alone. AI without concession buys surplus intelligence; concession without cost-effectiveness offers no priorities; and cost-effectiveness without AI leaves verification and remedy too expensive to maintain.

### §12.2 Living the way you find milk and a restroom for a child

Earlier in this chapter, I wrote about people who live less safely and criticized the nomad shortcut: privatizing the gains of mobility while leaving the burden of maintaining local institutions and everyday reciprocity to those who cannot leave. After laying out what I oppose, I want to be clear about the everyday way of living I actually stand behind.

People certainly have the right to pursue a better life, and there is nothing wrong with that. Still, for most of our lives, the world is held together by experience and compromise under limited resources, much like a mother figuring out on the fly where to find milk or a restroom for a child. There is nothing romantic about this work; it is tedious, tiring, on-the-spot labor full of makeshift adjustments. When conditions fall short, the caregiver has to scan the surroundings, take stock of what is at hand, accept a workable second-best option, and handle the immediate need. This kind of labor, staying on site and working out a solution in place, holds up everyday life for most people, standing in direct contrast to walking away for arbitrage and taking only ready-made advantages.

For that reason, I should not assume I am entitled to the very best of everything. Expectations like that wear a person down. What I need to ask myself more often is: given the conditions I have right now, what else can I do?

Asking that question does not mean resigning myself to things as they are. Look back at the World Health Organization figures cited in §1.1: in 2023, about 260,000 women died during pregnancy or around childbirth, and the global maternal mortality ratio was 197 per 100,000 live births. Although that is down about 40% since 2000, over 90% of those deaths occurred in low- and lower-middle-income countries, and most were preventable. Those numbers remind me that while risk is being shared and reduced by others, that protection has not reached everyone. Facing preventable deaths, asking what else we can do demands that we keep improving institutions, and it reminds me that contentment can never be used as an excuse to leave others enduring avoidable harm.

In my own daily life, this mindset connects directly to the relative safety I have argued for throughout this piece: bounded downside, recoverable failure, and traceable actions, built on compromise, cost-effectiveness, and AI. Under tight constraints, AI can help in small, practical ways. When I need to get an everyday errand done on a tight budget and schedule, my persistent agent can map out the rules and steps and line up a few workable options, cutting down on wasted trial and error while leaving a traceable record. When I make an open-source contribution in an unfamiliar codebase, it can help me sort through error messages and map out the scope of a change so I can make a small bit of progress in limited spare time, knowing I can roll it back immediately if a try goes wrong.

Tools like these will not conjure up a perfect world. They simply give me a bit more room to maneuver under the conditions I already have, so life can keep moving forward steadily.

## §13 An interface that keeps the person

An interface for datafying everyday tasks should do one disciplined thing: turn every task into an auditable record while keeping intent and veto power permanently in human hands.

![A US Air Force captain signs off a maintenance logbook, January 2002: intent, evidence and sign-off in one record](figs/n73-maintenance-logbook-signed-inspection.webp)
*A US Air Force captain signs off a maintenance logbook, January 2002: intent, evidence and sign-off in one record. Department of Defense. American Forces Information Service. , Public domain, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:US_Air_Force_%28USAF%29_Captain_%28CPT%29_Tom_P._Jackson_%28left%29,_a_Pilot_with_the_108th_Air_Refueling_Squadron_%28ARS%29,_signs_off_a_maintenance_aircraft_log_book_while_USAF_MASTER_Sergeant_%28M_-_DPLA_-_87f6e9ce70b8156097b556415af74a36.jpeg).*

Its minimal form is the **Task Record**, containing eight fields:

- **Intent**: who initiated the task and what outcome is sought;
- **Constraints**: budget, deadline and forbidden actions;
- **Reversibility tier**: green, yellow or red (§11);
- **Evidence**: screenshots, emails, call summaries or server-side logs;
- **Approval points**: where human sign-off occurred;
- **Cost**: token dollars and funding source (amortised subscription, API credit or Gemini);
- **Outcome and executor**: whether executed by an agent or by the person (red-lane actions must always be executed by the person);
- **Lesson**: what gets converted into a regression test (§5).

Two principles anchor this interface. The first is human subjectivity: goals originate exclusively from the person, agents never invent their own objectives, and every red-lane action requires human approval (§11). The second is service orientation: datafication should support a person's capacity to serve others and remain accountable inside real communities instead of retreating into pure arbitrage, which ties back directly to §12.

## §14 Closing

Back at the desk in §0, with too many obligations arriving at once and too few hours to clear them by hand, relative safety turns out to be a humble practice: it does not abolish the unknown, but keeps a person recoverable inside it.

![The Bonatzbau, the historic building of Tübingen University Library](figs/n74-universit-tsbibliothek-t-bingen.webp)
*The Bonatzbau, the historic building of Tübingen University Library. Felix König, CC BY 3.0, via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Bonatzbau_Universit%C3%A4tsbibliothek_T%C3%BCbingen_M%C3%A4rz_2016.jpg).*

Nothing created can bear justice, and a person can act only inside a finite ledger; safety has the exact same shape. This essay has tried to show a recursive, fractal structure: we can approach absolute safety indefinitely while always leaving a blank space. Instead of a summary, the honest ending is to draw that blank clearly by returning to the four moves that repeat at every scale: name the absolute unknown, turn the relative unknown into the known, make failure recoverable, and leave the remaining blank honestly. Once all four moves are finished at every layer, the blank is still there, only no longer frightening.

Because what hurts most is usually worrying about the future (§4.1), closing should not manufacture new anxiety. Stating where a system stops is a boundary, not a warning, and carries no judgement toward anyone outside it. This essay does not promise ultimate answers for those who never read it, who do not trust AI, whose deeply conservative faith meets misfortune, or who were not born in peaceful times; it simply marks where its own ledger ends.

And that blank space is also where the next round of progress begins (§4.2). The floor above zero on the transfer-loss curve is not a flaw in the design; it is the room left for intuition, for other people, and for the unknown.

## Appendix: reference tables for §9

A snapshot of the linked pages on the dates shown; prices and rules change.

### Table A0. The same four moves at every scale

| Scale | 1. Name the blank | 2. Relative unknown → known | 3. Make failure recoverable | 4. What is not promised |
| --- | --- | --- | --- | --- |
| Era and region (§1.1, §9.1) | War; place and time of birth | Oral histories from people around us; "hassle × safety" service profiles | Multi-region identity and assets; no single-centre bet | Those not born in peaceful times |
| Cross-jurisdiction: studying abroad (§9.4) | Sudden shifts in visa and immigration rules | Local procedure profiles; accounts from older students | Identities, phone numbers, accounts and insurance across two jurisdictions backing each other up | Visa outcomes or policy direction |
| Craft and household (§2.1, §2.2) | Who is truly skilled and who can be trusted | Apprenticeship and guild-style verifiable credentials | Skills passed across multiple teachers and lineages, never tied to one person | Talent or fortune |
| Individual and attention (§4–§7) | Failing an exam, job loss, illness | Ledgers and datafication; `$/verified task` | Long-tail safety on the 2nd through *n*-th attempts | The first failure |
| Delegation chain (§3, §8–§11) | The absolute unknown inside the model itself | Permission envelopes, action descriptors, audit logs | Reversible actions, *k*-of-*n* recovery, offline roots | Every single action being right |
| Single action (§11.1) | Unseen states in a web page or app | Ground-truth parameters from the execution layer | Review before commit; buffers | Complete immunity to injected content |

### Table A1. Regional services: hassle and safety anchors (§9.1)

| Service | Region | Hassle (as stated on source page) | Safety anchor (as stated on source page) | Source and date |
| --- | --- | --- | --- | --- |
| Deposit protection | EU (incl. Germany, France, Netherlands) | Account-opening conditions: not listed here | €100,000 per depositor; page does not detail exceptions or per-bank aggregation | [ECB](https://www.ecb.europa.eu/explainers/tell-me-more/html/deposit_guarantee.en.html), page 2018-04-11 |
| Deposit protection | United States | Account-opening conditions: not listed here | `$250,000` per depositor, per FDIC-insured bank, per account ownership category | [FDIC](https://www.fdic.gov/resources/deposit-insurance/understanding-deposit-insurance), page updated 2024-04-01 |
| Deposit protection | China | Account-opening conditions: not listed here | ¥500,000 per depositor per insured institution; accounts at the same institution aggregated, principal and interest combined; PBOC may adjust limit with State Council approval | [People's Bank of China (English)](https://camlmac.pbc.gov.cn/en/3688253/3689006/2025080817514348530/index.html), regulation effective 2015-05-01, page updated 2018-11-29 |
| Deposit protection | Canada | Account-opening conditions: see §9.4 | CA$100,000 per deposit category (principal and interest), across nine categories calculated separately, per member institution; page notes proposed revisions to the deposit insurance framework are not yet in force | [CDIC: What's covered](https://www.cdic.ca/depositors/whats-covered/), page modified 2026-11-30 |
| Deposit protection | Australia | Account-opening conditions: see §9.4 | A$250,000 per account holder per authorised deposit-taking institution (ADI) | [APRA: FCS overview](https://www.apra.gov.au/about-financial-claims-scheme), undated |
| Deposit protection | Macao | Account-opening conditions: see §9.4 | Deposit Protection Fund compensation cap of MOP 800,000 per depositor per participating institution, effective 2024-10-01 (Administrative Regulation No. 29/2024, Arts. 1 & 3), repealing Administrative Regulation No. 23/2012 (which set MOP 500,000) | [Admin. Reg. No. 29/2024 full text (Official Gazette No. 38, Series I, 2024-09-16; Legal Affairs Bureau)](https://bo.dsaj.gov.mo/bo/i/2024/38/regadm29_cn.asp); [AMCM press release, 2024-09-16](https://www.amcm.gov.mo/zh-hant/news-notice/statement/detail/20240916DPF/1134); [gov.mo news, 2024-09-16](https://www.gov.mo/zh-hant/news/1091593/); prior cap: [Admin. Reg. No. 23/2012 (Official Gazette No. 41, 2012)](https://bo.dsaj.gov.mo/bo/i/2012/41/regadm23_cn.asp); checked 2026-12-09 |
| Deposit protection | United Kingdom | Account-opening conditions: not listed here | FSCS: £120,000 per eligible depositor per bank (multiple brands under the same banking group combined); joint accounts counted per person; raised from £85,000 on 2025-12-01; separate "temporary high balance" protection also applies | [FSCS: Banks & savings](https://www.fscs.org.uk/what-we-cover/banks-building-societies-credit-unions/), checked 2026-12-09 |
| Deposit protection | Japan | Account-opening conditions: not listed here | Deposit Insurance (DICJ): ¥10,000,000 principal plus interest accrued before failure per financial institution per depositor; "payment and settlement deposits" meeting three conditions (e.g., non-interest-bearing ordinary deposits, current deposits) are fully protected; excess paid according to the failed institution's remaining assets and may be reduced | [DICJ: Basics](https://www.dic.go.jp/yokinsha/kihon.html), checked 2026-12-09 |
| Deposit protection | South Korea | Account-opening conditions: not listed here | Deposit Insurance (KDIC): KRW 100,000,000 combined (principal plus interest) per depositor per financial institution (not split by deposit type or branch; foreign-currency deposits included; applies to legal entities too); interest uses the lower of the agreed rate and KDIC's determined rate; loans at the same institution offset against deposits before coverage applies; raised from KRW 50,000,000 on 2025-09-01 (covering earlier deposits too); DC/IRP retirement pensions, pension savings (trust/insurance) and accident insurance payouts each have a separate KRW 100,000,000 limit; excess is distributed pro rata in liquidation | [KDIC: Protection limits](https://www.kdic.or.kr/sp/dpstrprot/ProtSystProtLmts/selectScrn.do); [KDIC homepage banner](https://www.kdic.or.kr/sp/main.do); checked 2026-12-09 |
| Deposit protection | Singapore | Account-opening conditions: not listed here | SDIC Deposit Insurance: S$100,000 aggregated across insured deposits at the same member bank or finance company; CPF Investment Scheme and Retirement Scheme funds receive a separate S$100,000 limit | [SDIC homepage](https://www.sdic.org.sg/), checked 2026-12-09 |
| Deposit protection | Hong Kong | Account-opening conditions: not listed here | Deposit Protection Scheme: HK$800,000 per depositor per bank across combined accounts; raised from HK$500,000 on 2024-10-01 under the Deposit Protection Scheme (Amendment) Ordinance 2024 (passed July 2024, effective in two phases: Phase 1 on 2024-10-01 including the higher limit; Phase 2 on 2025-01-01 including enhanced protection during bank mergers and acquisitions; the history page notes HK$500,000 was set by the 2010 amendment) | [Deposit Protection Board](https://www.dps.org.hk/en/); [History of Deposit Protection in Hong Kong](https://www.dps.org.hk/en/about-us/history-of-deposit-protection-in-hong-kong/); checked 2026-12-09 |
| Online shopping returns | EU | Buyer pays return postage by default (unless the seller offers to pay or failed to inform the buyer beforehand); statutory exceptions apply (e.g., custom-made goods, perishables, unsealed audio/video or software) | 14-day no-reason withdrawal right, counted from receipt of goods | [Your Europe](https://europa.eu/youreurope/citizens/consumers/shopping/returns/index_en.htm), checked 2026-04-28 |
| Online shopping returns | China | Consumer bears return shipping by default unless otherwise agreed; certain items excluded if confirmed at purchase | 7-day no-reason return from receipt of goods; seller must refund within 7 days of receiving returned goods; platforms must contract with merchants, publish return rules and monitor compliance | [Measures text (gov.cn)](https://www.gov.cn/zhengce/2020-11/03/content_5723721.htm), effective 2017-03-15; [Consumer Protection Law Art. 25 reprint](https://m.gmw.cn/2025-06/16/content_1304061042.htm), search excerpt |
| Electronic ID | EU | Rollout uneven across member states: reports indicate 24 of 27 states will miss the 2026-12-24 deadline, with 3 delivered; Italy has nearly 8 million monthly active users, Germany targets 2027-01, and the Netherlands delayed until late 2027 (pilot had only 57 users); use is voluntary and paper IDs remain valid | Member states must offer at least one wallet by 2026-12-24; regulated entities must accept it roughly a year later, businesses by 2027-12-24 and banks from 2027-07 | [Euronews](https://www.euronews.com/2026/09/16/eu-digital-wallet-24-of-27-members-will-miss-the-deadline), 2026-09-16; [Namirial](https://www.namirial.com/en/blog/stories/status-check-eudi-wallet/), 2026-04-09 |
| Electronic ID | France | FranceConnect signs in via existing accounts (impots.gouv, ameli, La Poste digital identity, msa); FranceConnect+ covers more sensitive procedures, with eligibility depending on the chosen digital identity; France Identité requires a bank-card-sized French national ID card, and the page does not state directly whether foreign nationals can use it | Foreign Ministry page notes La Poste digital identity reaches "substantiel" assurance level; eligibility of foreign students for La Poste digital identity and FranceConnect account recovery details are not covered on these pages | [service-public: FranceConnect](https://www.service-public.gouv.fr/P10013?lang=en); [FranceConnect+](https://www.franceconnect.gouv.fr/franceconnect-plus/); [service-public: France Identité](https://www.service-public.gouv.fr/particuliers/actualites/A18920?lang=fr); [Foreign Ministry FAQ](https://www.diplomatie.gouv.fr/fr/services/faq/vote-par-internet/14-quelle-est-la-difference-entre-l-identite-numerique-france-identite-et-l-identite-numerique-la) |
| Electronic ID | Netherlands | DigiD requires a BSN, a municipally registered address and a mobile phone; the activation letter is mailed to the registered address; in-app ID verification does not accept foreign IDs or residence permits; optional 6-digit SMS code per login | Forgetting both username and password requires reapplying from scratch (support cannot reveal usernames); if a phone is stolen, the app on that device can be deactivated in My DigiD; once "always two-step login" is enabled, phone numbers can only be changed via the app | [DigiD: Apply](https://www.digid.nl/en/apply-and-activate/apply-digid); [DigiD app](https://www.digid.nl/en/login-methods/digid-app); [SMS verification](https://www.digid.nl/en/login-methods/sms-verification); [Username & password](https://www.digid.nl/en/login-methods/username-and-password); [Fraud or abuse](https://www.digid.nl/en/security/fraud-or-abuse) |
| Electronic ID | Canada | IRCC uses two account types: a secure account accessed via GCKey or Sign-In Partner (online banking), and an email-based portal; GCKey logins require two-factor authentication via an authenticator app or email code (2025-01-14) | The current GCKey page (2026-09-10) does not mention passkeys; a Canadian Digital Service blog post (2025-02-12) lists passkeys as a planned feature of GC Sign in | [IRCC: Account types](https://www.canada.ca/en/immigration-refugees-citizenship/services/application/ircc-accounts.html); [IRCC: 2FA](https://www.canada.ca/en/immigration-refugees-citizenship/services/application/two-factor-authentication.html); [GCKey](https://www.canada.ca/en/government/sign-in-online-account/gckey.html); [CDS blog](https://digital.canada.ca/2025/02/12/streamlining-government-services-introducing-gc-sign-in) |
| Electronic ID | Australia | myGov offers three login paths: Digital ID (such as myID), passkeys, or username and password plus MFA (SMS or authenticator); the myGov Code Generator App retires on 2027-02-28; myID Standard strength accepts any two listed documents including a visa verified via foreign passport | ImmiAccount (visa portal) prefers an authenticator app for MFA, with email verification codes as fallback (noted on the page as less secure) | [myGov: Sign in](https://my.gov.au/en/about/help/mygov-website/sign-in-to-mygov) (2026-11-19); [myGov: Passkeys](https://my.gov.au/en/about/help/mygov-website/sign-in-to-mygov/use-passkeys) (2026-08-24); [ATO: myID](https://www.ato.gov.au/online-services/online-services-for-individuals-and-sole-traders/increase-your-online-security-with-myid/strengthen-your-sign-in-with-myid); [Home Affairs: ImmiAccount MFA](https://immi.homeaffairs.gov.au/help-support/applying-online-or-on-paper/online/mfa-for-immiaccount) (2026-10-07) |
| Electronic ID | Macao | Online registration for "Macao One Account" is limited to Macao residents and non-resident workers; counter registration accepts documents including special stay permits and Chinese passports; holders of non-Macao IDs must visit a service point in person to activate security verification codes | Whether mainland students holding a student stay permit can open an account is not stated explicitly on these pages | [gov.mo: Macao One Account registration](https://www.gov.mo/zh-hant/services/ps-1047/ps-1047a/) (2025-10-06); [gov.mo: Macao One Account FAQ](https://www.gov.mo/zh-hant/services/ps-1047/faqs/) |
| Passport | Germany | In-person appearance required (appointment needed in Munich); from 2025-05-01 Munich accepts only certified digital photos; valid 10 years for ages 24+, 6 years under 24; Munich express surcharge €32 (approx. 3–6 business days); temporary passport valid up to 1 year and not accepted by all countries; some cities offer direct mail delivery to one's address (signed in person with ID, single delivery attempt) | Loss or theft must be reported in person to the passport authority or police; official pages list no guarantee terms | [Munich](https://stadt.muenchen.de/service/zh-CN/info/hu-zhao/10496200/); [Berlin](https://service.berlin.de/dienstleistung/121151/); [Cologne](https://www.stadt-koeln.de/service/produkte/reisepass); [Karlsruhe](https://web1.karlsruhe.de/service/Buergerdienste/leistung.php?id=147) |
| Passport | China (overseas) | Examples: Consulate-General in Hamburg resumed offline biometric collection and in-person interviews from 2023-02-20; Chinese diplomatic missions in the US introduced "online application + in-person fingerprint collection" from 2024-11-18, allowing elderly, ill, disabled or distant applicants to explain their reason in the app and use "online application + two-way mail" (under-16s exempt from in-person fingerprints); passport fee `$18`, mailing service fee `$5` (when mailed only), `$23` total paid online in app; all submitted via the "China Consular" app, which accepts email or CN/US/CA/SG/UK mobile numbers for registration and national ID or passport number for real-name verification | Official pages list no guarantee terms; procedures vary by consular district | [China News Service (Hamburg, 2023-02-17)](https://www.chinanews.com.cn/hr/2023/02-17/9955258.shtml); [Chinese Embassy in US notice](https://us.china-embassy.gov.cn/lsfw/zj/zytz/202412/t20241219_11504887.htm); [Chinese Embassy in US fees](https://us.china-embassy.gov.cn/lsfw/zj/hzlxz/202204/t20220416_10668741.htm) |
| Mobile carrier | Germany | Identity verification required before activating prepaid SIMs (since 2017-07; now under § 172 TKG); Federal Network Agency specifies permitted methods; e.g., Telekom's page (undated) states prepaid SIMs activate only via the MeinMagenta App using a German ID, passport or residence permit, not temporary papers | Number bound to ID document; guarantee terms not listed on these pages | [EVZ, updated 2026-03-25](https://www.evz.de/en/topics/living-in-germany/telecommunication/); [Bundesnetzagentur](https://bundesnetzagentur.de/DE/Fachthemen/Telekommunikation/OeffentlicheSicherheit/IdentverfahrenPrepaid/start.html); [Telekom](https://www.telekom.de/unterwegs/de/tarife/prepaid/aktivierung); [Thales](https://www.thalesgroup.com/en/markets/digital-identity-and-security/mobile/customer-cases/identity-verification-service-for-telefonica); all search excerpts |
| Mobile carrier | China | Valid ID required for truthful registration on signup (Provisions on Real-Name Registration of Telephone Users, effective 2013-09-01); carriers retain ID records during service and for two years after termination; physical outlets require facial-recognition matching from 2019-12-01; where one ID already holds 5 or more SIMs with the same carrier's provincial branch, new SIMs must be opened at an operator-owned branch (2016 notice) | "One-ID Check" service (launched 2021-09-14) lets users check how many mobile numbers are registered under their national ID | [gov.cn Gazette](https://www.gov.cn/gongbao/content/2013/content_2473882.htm); [DigiChina](https://digichina.stanford.edu/?p=267); [Ifeng Tech](https://tech.ifeng.com/c/7s2m55YizZo); [Qianzhan (CNS)](https://www.qianzhan.com/news/detail/486/160524-03c14bf9.html); [The Paper](https://www.thepaper.cn/newsDetail_forward_14496557); all search excerpts (gov.cn excerpt includes regulatory text without full page read) |
| Mobile carrier | France | Activating a prepaid SIM requires presenting an ID document—passport or residence permit accepted (Orange page states since 2016) | Guarantee terms not listed on this page | [Orange (commercial source)](https://boutique.orange.fr/infos-conseils/forfaits-mobiles/acheter-carte-sim-prepayee.html) |
| Mobile carrier | Netherlands | Prepaid: KPN states inserting the SIM and making a call or sending an SMS activates it automatically with no ID step; Odido treats "registration" as optional (linking the SIM to an account grants €5 credit). Postpaid: public ID checklists were not found on the three major carriers' websites; Odido's support chatbot (2026-12-09) listed only Dutch-issued IDs, driving licences and passports, referring other IDs to a phone advisor. Vodafone's consumer general terms (2026-03-25) Clause 2.2 allow refusing contracts after credit/risk checks without giving reasons, and Clause 9.9 allow reporting arrears to Stichting Preventel. Government-recognised IDs include Dutch foreign-national documents (residence permits), though that rule governs identification to police and carriers set their own acceptance policies | No mandatory national prepaid registration: the Minister of Justice and Security's 2019 letter to Parliament concluded mandatory registration offered "no significant benefit"; a 2022 draft Number Policy Bill noted existing telecom law already provided a statutory basis for subordinate regulation and promised further review of effectiveness and proportionality (whether subsequent rules were enacted has not been verified) | [KPN: Welkom Prepaid](https://www.kpn.com/welkom-prepaid); [Odido FAQ: Prepaid registreren](https://www.odido.nl/service/veelgestelde-vragen/hoe-kan-ik-mijn-prepaid-simkaart-registreren/000453616) (commercial, undated); [Kamerstuk 29 279 nr. 534, 2019-08-27](https://zoek.officielebekendmakingen.nl/kst-29279-534.html); [internetconsultatie: Wetsvoorstel nummerbeleid, 2022-07-11 to 09-30](https://internetconsultatie.nl/nummerbeleid); [Vodafone consumer terms, 2026-03-25](https://www.vodafone.nl/content/dam/vodafone/downloads/voorwaarden/2026/Algemene_voorwaarden_25_maart_2026%20(abonnementen%20op%20of%20na%2015-09-2023).pdf); [Rijksoverheid: Accepted IDs](https://www.rijksoverheid.nl/onderwerpen/identificatieplicht/vraag-en-antwoord/met-welke-identiteitsbewijzen-kan-ik-mij-identificeren); [KPN: Contract transfer](https://www.kpn.com/service/ugs/contract-overnemen) |
| Mobile carrier | Canada | CRTC Wireless Code: carrier-supplied devices must be unlocked; contracts with early cancellation fees carry at least a 15-day trial period; users may cancel at any time; no official eSIM statement found on this page | The Wireless Code itself provides regulatory protection | [CRTC: Wireless Code](https://crtc.gc.ca/eng/phone/mobile/codesimpl.htm) |
| Mobile carrier | Australia | Activating a prepaid SIM requires ID verification (e.g., two Category A documents, or one Category A plus two Category B documents); ACMA's page gives only an Australian passport as an example and does not state whether foreign passports qualify; no official eSIM statement found | Calling 000 is free over any nearby mobile network, not just one's own carrier | [ACMA: Prepaid ID checks](https://www.acma.gov.au/id-checks-prepaid-mobiles); [ACMA: Emergency calls](https://www.acma.gov.au/emergency-calls) |
| Mobile carrier | Macao | CTM: prepaid real-name registration requires presenting an original ID card or valid passport; non-Macao ID holders are capped at 3 SIMs per person (effective 2025-11-21); page does not state whether the Mainland Travel Permit for Hong Kong and Macao is accepted | Not listed on this page | [CTM (commercial source)](https://www.ctm.net/en-US/biz/T31-010010010200020/20258/f0abc237e357423ea389858ae7c5b0e1.html) |
| Mobile carrier | Hong Kong | Under the Telecommunications (Registration of SIM Cards) Regulation, prepaid SIMs require real-name registration using ID document details (HKID, or travel documents / other accepted IDs for visitors); capped at 10 SIMs per person per carrier and 25 per company; under-16s require an adult guarantor (18+); unregistered prepaid SIMs stopped working on 2023-02-24 | Guarantee terms not listed on this page | [3 Hong Kong: Real-name registration](https://web.three.com.hk/prepaid/realnameregistration/index-en.html) (commercial source) |
| Email | Various regions | See Table A2 in the appendix | See §9.2 | §9.2 |

### Table A2. Email providers and plans (§9.2)

| Category | Plan | Price (as stated on page) | Storage and domains (as stated on page) |
| --- | --- | --- | --- |
| Free personal | Proton Free | `$0` | 1 GB; 1 address; no custom domain |
| Paid personal | Fastmail Individual | `$6`/month; `$5`/month billed annually (`$60` total); tax excluded | 60 GB (incl. 10 GB files); custom domains supported (count unstated) |
| Paid personal | Proton Mail Plus | `$3.99`/month billed over 12 months (`$47.88` total; struck-through `$4.99`); only 1-month and 12-month options shown; currency code unstated on table (switcher includes CHF, EUR, USD); tax status unstated | 15 GB; 10 addresses; 1 custom domain |
| Paid personal | Proton Unlimited | `$9.99`/month, 12 months `$119.88` (struck-through `$12.99`) | 500 GB; 15 addresses; 3 custom domains |
| Paid personal | mailbox.org Standard | €4/month; annual €3/month (€36/year); VAT included at user's country rate | 20 GB; 25 `@mailbox.org` aliases; up to 50 aliases on custom domains |
| Paid personal | mailbox.org Premium | €12/month; annual €9/month (€108/year) | 50 GB; 25 `@mailbox.org` aliases; up to 250 aliases on custom domains |
| Entry | mailbox.org Light | €1/month, annual only (€12/year) | 2 GB; no custom domain; 3 `@mailbox.org` aliases |
| Multi-user | Fastmail Duo, Family | Duo `$10`/month (annual `$8`/month, `$96` total); Family `$14`/month (annual `$11`/month, `$132` total) | Duo: 2 users, 60 GB each; Family: up to 6 users, 60 GB each (another spot on the same page states 100 GB and 300 GB, inconsistent) |
| Domain-hosted | Migadu Micro, Mini, Standard, Maxi | `$19`, `$90`, `$290`, `$990`/year (Mini, Standard, Maxi also offer monthly `$9`, `$29`, `$99`; no monthly for Micro); currency code and tax status unstated | 5, 30, 100, 500 GB; unlimited domains (Micro has a "virtually unlimited" soft limit); daily inbound/outbound caps: 200/20, 1,000/100, 3,000/500, 10,000/2,000 |

Sources: [Fastmail](https://www.fastmail.com/pricing/), [Proton](https://proton.me/mail/pricing), [mailbox.org](https://mailbox.org/en/prices/), [Migadu](https://migadu.com/pricing/). Tax bases differ: Fastmail excludes tax, mailbox.org personal plans include VAT at the user's country rate, and Proton and Migadu do not state tax treatment on their pricing pages.

### Table A3. Cloud storage, domain registrars and eSIM plans (§9.2)

**Cloud storage (personal tiers, monthly)**

| Service | Free tier | Paid tiers (capacity: monthly price) | Currency and tax |
| --- | --- | --- | --- |
| Google One | 15 GB | 100 GB: €1.99; 2 TB (Google AI Plus): €9.99; 5 TB (Google AI Pro): €21.99; annual discount available (page states "save up to 16%", annual price not fetched) | EUR; tax status unstated |
| iCloud+ | 5 GB (stated on same page) | 50 GB: €0.99; 200 GB: €2.99; 2 TB: €9.99; 6 TB: €29.99; 12 TB: €59.99; monthly only | Eurozone row, tax included; US `$0.99`–`$59.99` (tax extra in some states); page 2026-09-16 |
| OneDrive (Microsoft 365) | 5 GB | Basic 100 GB: €2.00/mo or €20.00/yr; Single 1 TB: €10.00/mo or €99.00/yr (first-year promo €69.00); Family up to 6 users, 2 TB total: €13.00/mo or €129.00/yr; Premium up to 6 users, 2 TB total: €22.00/mo or €219.00/yr (first-year promo €149.00) | EUR (Germany page); tax status unstated; US page Basic `$1.99`/mo, `$19.99`/yr; Single and above bundle Office apps and Copilot |
| Dropbox | Basic 2 GB | Plus 2 TB: €9.99 (monthly price; annual billing option available) | EUR; tax status unstated |
| Proton Drive | 5 GB | Drive Plus 200 GB: `$4.99`; Unlimited 500 GB: `$12.99`; Duo 2 TB: `$19.99`; Family 3 TB: `$29.99` | USD, switchable to CHF or EUR; tax status unstated |
| Hetzner Storage Box | None | BX11 1 TB: €3.20; BX21 5 TB: €10.90; BX31 10 TB: €20.80; BX41 20 TB: €40.60 | EUR, VAT excluded; SFTP/Samba-style storage, not a sync drive |

**Domain registrars (`.com`, one year)**

| Registrar | First year | Renewal | Transfer | Privacy protection | Currency and tax |
| --- | --- | --- | --- | --- | --- |
| Cloudflare Registrar | `$11.17` | `$11.17` | Page states registration, transfer and renewal are all at cost | Page states free WHOIS redaction | USD; shown via search result page |
| Porkbun | `$11.81` | `$11.81` | `$11.81` | Free | USD |
| Namecheap | `$12.08` (promo, regular `$15.98`; `$6.48` first year for new customers with promo code) | `$19.98` | `$12.28` (promo) | Free, lifetime | USD |
| Gandi | €11.65 | €31.98 (€28.78 promotional rate for 2–9 year renewals) | €11.65 | Not mentioned on page | EUR, France price, tax excluded |

**eSIM (Europe regional plans)**

| Service | 10 GB / 30 days | Other tiers (as stated on page) | Currency |
| --- | --- | --- | --- |
| Airalo (Europe, 41 countries) | €19.00 | 1 GB/3 days €4.00; 20 GB/30 days €28.50; 20 GB/365 days €38.00; Unlimited 30 days €57.00 | EUR, switchable |
| Saily (Europe) | €33.99 | 1 GB/7 days €4.99; 5 GB/30 days €18.49; 50 GB/90 days €90.99 | EUR |
| Holafly (Europe) | No fixed-data tier | Unlimited only: 3 days `$11.90`; 10 days `$37.50`; 30 days `$76.50` | USD in table; checkout widget shows EUR (inconsistent currencies on same page) |

Sources (all commercial, read 2026-12-09): [Google One](https://one.google.com/about/plans), [Apple iCloud+ regional pricing](https://support.apple.com/en-us/108047), [Apple iCloud](https://www.apple.com/icloud/), [OneDrive pricing (Germany)](https://www.microsoft.com/de-de/microsoft-365/onedrive/onedrive-plans-and-pricing), [OneDrive free tier](https://www.microsoft.com/en-us/microsoft-365/onedrive/free-online-cloud-storage), [Dropbox](https://www.dropbox.com/plans), [Proton Drive](https://proton.me/drive/pricing), [Hetzner Storage Box](https://www.hetzner.com/storage/storage-box); [Cloudflare Registrar](https://www.cloudflare.com/products/registrar/), [Porkbun](https://porkbun.com/products/domains), [Namecheap](https://www.namecheap.com/domains/registration/gtld/com/), [Gandi](https://www.gandi.net/en/domain/tld/com); [Airalo Europe](https://www.airalo.com/europe-esim), [Saily Europe](https://saily.com/esim-europe/), [Holafly Europe](https://esim.holafly.com/esim-europe/).

### Table A4. Carriers: lowest published tiers (§9.2)

| Region | Carrier | Type | Lowest tier (as stated on page) | Billing cycle and contract | Notes |
| --- | --- | --- | --- | --- | --- |
| Germany | Telekom | Prepaid | MagentaMobil Prepaid S: €4.95/4 weeks, 1 GB; unlimited Telekom-network calls and SMS, 50 min to other German networks; €10 starting credit | Billed every 4 weeks; unused data expires | Next tier Prepaid M: €9.95/4 weeks, 20 GB with unused data rollover |
| Germany | Vodafone | Prepaid | CallYa Classic: €0 base fee, 3 ct/MB, 9 ct/min or SMS; CallYa Start: €4.99/4 weeks, 2 GB, unlimited calls and SMS within Germany | Every 4 weeks | €10 bonus for porting in a number |
| Germany | Vodafone | SIM-only contract | Mobil XS: 15 GB, €19.95/month (standard €29.95; page notes discount for first 24 months); unlimited calls and SMS | 24-month minimum term; €39.99 activation fee stated as refunded | Telekom contract prices could not be read (script-loaded page) |
| United Kingdom | Vodafone | Prepaid (Pay as you go Plus) | £10/30 days: 8 GB (27 GB for first 3 months under promo); unlimited calls and SMS | 30 days, auto-renewable, no contract, no credit check | Page stated promo ended 2026-12-08, though still displayed on 12-09 |
| United Kingdom | Vodafone | SIM-only contract | 1 GB: £16/month, £18.50 from 2027-04-01, £21 from 2028-04-01; unlimited calls and SMS | Page mentions 24-month, 12-month and 30-day terms; this card did not specify which term applied | Fixed annual price rises on 1 April printed beside the price |
| United Kingdom | EE | SIM-only contract | 25 GB: £13/month (Christmas online promo), £15.50 from 2027-03-31, £18 from 2028-03-31; unlimited calls and SMS | 24 months | EE prepaid plans did not load in the browser |
| Netherlands | KPN | Prepaid | Prepaid SIM €4.99 with €10 credit; bundles from €4 | No contract | No ID required to activate (see §9.1) |
| Netherlands | KPN | SIM-only contract | 0 GB: €16/month (unlimited calls/SMS, or 150 min/SMS); 10 GB: €19.50/month | Contract length not visible in the page excerpt | Up to €7.50/month off with KPN broadband |
| Netherlands | Odido | Prepaid | One-time €10 prepaid SIM incl. €10 credit (€5 credited after My Odido registration); €0.10/MB, €0.20/min, €0.15/SMS | No contract; top-ups from €10 | 1 GB bonus on first top-up |
| Netherlands | Odido | SIM-only contract | 2 GB + 120 min/SMS: €14.00/month on 2-year term, €16.50/month on 1-month term; 2 GB + unlimited calls: €16.50/month on 2-year term | Choice of 2-year, 1-year or 1-month term | €0 activation fee for new customers; 15-day cooling-off period |
| Mainland China | China Unicom | Postpaid (homepage, Beijing) | Cheapest featured homepage plan: "Tencent King Card" at ¥59/month for 20 GB; 5G Ice Cream at ¥199/month for 60 GB + 1,000 min | Unstated | Homepage featured selection rather than full tariff table; lower tiers were not publicly listed on the homepage |
| Mainland China | China Mobile | — | Official plan page requires mobile-number and verification-code login and could not be read | — | Requires login to inspect |
| Hong Kong | 3 Hong Kong | Prepaid (DIY Prepaid) | Local unlimited data daily rate "from HK$10/day" | No contract, no admin fee | SIM card price not listed on page; real-name registration required (see §9.1) |
| Hong Kong | 3 Hong Kong | SIM-only contract | 4.5G SIM monthly plan: HK$88/month for 16 GB local data + promotional 16 GB | 24 months | Also HK$98/month (20 GB) and HK$120/month (unlimited); csl website returned HTTP 503 and could not be read |

Sources (all commercial, read 2026-12-09): [Telekom Prepaid](https://www.telekom.de/unterwegs/tarife-und-optionen/prepaid-tarife); [Vodafone DE Prepaid](https://www.vodafone.de/privat/handys-tablets-tarife/prepaid-ohne-vertrag.html), [Vodafone DE SIM-only](https://www.vodafone.de/privat/handys-tablets-tarife/handyvertrag-ohne-handy.html); [Vodafone UK Prepaid](https://www.vodafone.co.uk/sim-only/pay-as-you-go-sim), [Vodafone UK SIM-only](https://www.vodafone.co.uk/mobile/best-sim-only-deals); [EE SIM-only](https://ee.co.uk/mobile/sim-only-deals); [KPN Prepaid](https://www.kpn.com/prepaid), [KPN SIM-only](https://www.kpn.com/mobiel/sim-only); [Odido Prepaid](https://www.odido.nl/mobiel-abonnement/prepaid-sim-only), [Odido SIM-only](https://www.odido.nl/mobiel-abonnement/sim-only); [China Unicom online store](https://www.10010.com/); [3 Hong Kong 4.5G SIM plans](https://web.three.com.hk/plans/simplan/index-en.html), [3 Hong Kong DIY Prepaid](https://www.three.com.hk/prepaid/DIY/en/).

### Table A5. Medicines: access and cross-border carrying rules (§9.3)

| Region and topic | Rules (as stated on source page) | Source and date |
| --- | --- | --- |
| Germany: prescriptions and fulfilment | Statutory-insurance prescription drugs are issued only as e-prescriptions (*E-Rezept*) since 2024-01-01; redeemable via health insurance card, E-Rezept App, pharmacy app (CardLink) or paper pickup code, at both local and online pharmacies | [BMG: E-Rezept](https://www.bundesgesundheitsministerium.de/themen/digitalisierung/e-rezept), page 2025-10-27 |
| Germany: co-payments | Currently 10% of the drug price, minimum €5, maximum €10, never exceeding the drug price itself, applying in principle to online pharmacies as well. Under the enacted *GKV-Beitragssatzstabilisierungsgesetz*, co-payments rise from 2027-01-01 to minimum €7.50, maximum €15 (roughly a 50% increase), while annual burden caps (2%/1%) stay unchanged. The BMG page (2026-09-08) still reflects only the current rule | [BMG: Zuzahlung](https://www.bundesgesundheitsministerium.de/themen/krankenversicherung/arzneimittelversorgung/zuzahlung), page 2026-09-08 (does not yet list the 2027 change); [TK](https://www.tk.de/techniker/versicherung/tk-leistungen/gesundheitsreform-2026-2027-zusammenfassung-2221204), 2026-11-02; [Pharmazeutische Zeitung](https://www.pharmazeutische-zeitung.de/gkv-spargesetz-tritt-morgen-in-kraft-167155/) (search excerpt) |
| Germany: bringing medication on entry | Travellers may bring a "usual personal need", generally up to a 3-month supply, whether prescription or not, duty-free within that quantity. Narcotics require carrying a prescription or certificate; entering from Schengen countries requires a Schengen Convention Art. 75 certificate (form from BfArM). Counterfeit medicines are strictly prohibited | [BMG: Arzneimittel aus dem Ausland](https://www.bundesgesundheitsministerium.de/arzneimittel-aus-dem-ausland), page 2025-12-02 |
| Germany: mail-order from abroad | Permitted only from EU/EEA pharmacies authorised for mail-order sales, and only for medicines approved or registered in Germany; the seller must display the EU common logo | Same source |
| EU: online pharmacy logo | Under Directive 2011/62/EU and Implementing Regulation 699/2014, legal online pharmacies must display the common logo since 2015-07-01. The logo shows the national flag of the country of registration, and clicking it must open the pharmacy's entry in that national authority's registry; a logo displaying the EU flag is illegal. Member states may prohibit online sale of prescription medicines | [European Commission](https://health.ec.europa.eu/medicinal-products/eu-logo-online-sale-medicines_en) |
| Mainland China: online sales | *Measures for the Supervision and Administration of Online Drug Sales* (SAMR Order No. 58, effective 2022-12-01): selling prescription drugs online to individuals requires verifying prescription authenticity, real-name registration and prescription review before sale; vaccines, blood products, narcotics, psychotropic drugs and other specially controlled medicines may not be sold online; platforms must establish prescription-review and real-name purchasing systems | [gov.cn Gazette](https://www.gov.cn/gongbao/content/2022/content_5717002.htm); [NMPA](https://www.nmpa.gov.cn/directory/web/nmpa/yaowen/ypjgyw/ypyw/20220901163607150.html), 2022-09-01; search excerpts |
| Mainland China: bringing medication on entry | *Measures for the Supervision of Entry and Exit Baggage Articles* (GAC Order No. 276, effective 2025-04-01): the word "medication" never appears in Order No. 276; medicines fall under Art. 5 ("reasonable personal use") and Art. 6 (restricted articles must meet value/quantity limits and submit certificates). Narcotics and Category I psychotropic drugs are governed separately by Art. 44 of the *Regulations on the Administration of Narcotic Drugs and Psychotropic Drugs*: individuals carrying a medical diagnosis certificate from a medical institution and personal ID may bring up to the maximum quantity on a single prescription, released by customs on a "personal use, reasonable" basis. Category II psychotropic drugs are not mentioned in Art. 44 | [gov.cn Order No. 276](https://www.gov.cn/zhengce/zhengceku/202502/content_7005697.htm), effective 2025-04-01; [Regulations on Narcotic & Psychotropic Drugs (2016 rev.)](https://www.gov.cn/gongbao/content/2016/content_5139413.htm); [GAC Announcement No. 43 of 2025](https://www.gov.cn/zhengce/zhengceku/202504/P020250404445611224125.pdf) (search excerpt) |
| Mainland China: entry/exit declaration (both directions) | Under GAC Order No. 276, baggage must be for reasonable personal use, with excess handled as cargo (Art. 5); restricted items must meet limits and submit certificates (Art. 6). Entry (Art. 9) and exit (Art. 10) list situations requiring written declaration, including restricted items exceeding limits or requiring certificates, and blood, human tissues or biological products. Travellers required to declare or unsure of the rules must use the Red Channel (Art. 12); failing to declare in writing before inspection counts as undeclared (Art. 11). The word "medication" does not appear in the text | [gov.cn Order No. 276](https://www.gov.cn/zhengce/zhengceku/202502/content_7005697.htm), effective 2025-04-01 |
| Mainland China: narcotics and Category I psychotropics (entry/exit) | Individuals carrying a medical institution's diagnosis certificate and personal ID may bring up to the maximum single-prescription quantity of narcotics and Category I psychotropic drugs, released by customs on a "personal use, reasonable" basis. Medical personnel carrying small quantities must hold a "Certificate for Carrying Narcotic Drugs and Psychotropic Drugs" issued by provincial-level or higher drug authorities. Category II psychotropics are not addressed in this article | [Regulations on Narcotic & Psychotropic Drugs, Art. 44](https://www.gov.cn/gongbao/content/2016/content_5139413.htm) (2016 revision; later amendments not verified) |
| Mainland China: bringing medication from abroad (third-party summary) | Third-party summary states: written declaration, Red Channel, present medical diagnosis certificate and ID, capped at single-prescription maximum. Cites a 2024 Shanghai municipal English page rather than primary GAC rules; treated as a lead only | [canibringto.com](https://www.canibringto.com/zh/items/medication/), checked 2026-12-06 |
| Taiwan: bringing medication on entry | Prescription drugs without a doctor's prescription: max 2 months' supply; with a prescription: reasonable prescribed amount up to 6 months. OTC drugs: max 12 bottles/boxes per type, 36 total. Controlled drugs: must carry physician prescription (or supporting proof), capped at reasonable prescribed amount up to 6 months, and avoid bringing back products containing Taiwan-controlled ingredients. Mailing general drugs into Taiwan requires prior TFDA approval; controlled drugs may not be mailed or couriered | [TFDA press release, 2025-06-25](https://www.fda.gov.tw/TC/newsContent.aspx?cid=4&id=t623657) |
| United Kingdom: bringing medication on entry | Non-UK residents must carry a letter of proof stating their name, travel dates, list of medicines (quantity, dose and strength) and the prescriber's signature; max 3 months' supply (excess or mailed medicines are confiscated); Schedule 1 drugs require a licence; larger quantities must be obtained from a UK doctor | [gov.uk: Take medicine in or out of the UK](https://www.gov.uk/take-medicine-in-or-out-uk) |
| United Kingdom: medicines containing controlled drugs | Under personal import policy, visitors need no licence when carrying personally: Schedule 2–4 (Part I) drugs lawfully prescribed and dispensed in their usual country of residence, up to 3 months' supply; Schedule 4 Part II and Schedule 5 drugs are also included. A doctor's letter is recommended rather than mandatory and should show the supply does not exceed 3 months | [gov.uk: Travelling with medicine containing controlled drugs](https://www.gov.uk/government/publications/personal-import-export-licence-application-form), updated 2023-04-11 |
| United States: bringing medication on entry | The FDA allows foreign nationals to carry or ship a 90-day supply; those staying longer than 90 days may have additional supply shipped separately | [FDA: Personal Importation](https://www.fda.gov/importeddrugs), 2025-08-18 |
| United States: controlled drugs and border inspection | Whether medicines containing controlled substances may be imported is generally decided by the DEA; CBP advises keeping original packaging and carrying an English prescription or doctor's letter | [FDA](https://www.fda.gov/importeddrugs), 2025-08-18; [CBP](https://www.cbp.gov/travel/international-visitors/kbyg/prohibited-restricted), 2025-03-14 |
| Japan: bringing medication on entry | Limits without an Import Confirmation Certificate: 1 month's supply for prescription drugs and poisonous/deleterious drugs per usage/dosage; 2 months for other oral medicines; 24 units per item for external-use medicines. Exceeding limits requires applying to the Regional Bureau of Health and Welfare for an Import Confirmation Certificate (which replaced *Yakkan Shoumei* on 2020-09-01); certain ingredients require confirmation regardless of quantity | [MHLW](https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/iyakuhin/kojinyunyu/topics/tp010401-1.html); [Kinki Regional Bureau of Health and Welfare](https://kouseikyoku.mhlw.go.jp/kinki/gyomu/gyomu/yakkan/cust_kojin.html), 2026-02-09 |
| Japan: narcotics, stimulant raw materials and psychotropics | Narcotics (morphine, fentanyl, oxycodone, codeine, etc.) and stimulant raw materials (such as lisdexamfetamine/Vyvanse and pseudoephedrine) require prior Regional Bureau permission applied for at least 14 days ahead, carried personally. Amphetamines (including Adderall) are prohibited. Psychotropics (page lists methylphenidate, zolpidem, alprazolam, etc.) require no certificate within tabulated quantities; exceeding limits or injectables require a doctor's certificate | [MHLW Narcotics Control Dept. (English)](https://www.ncd.mhlw.go.jp/en/application2.html); [MHLW](https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/iyakuhin/kojinyunyu/topics/tp010401-1.html) |
| South Korea: bringing medication on entry | From 2026-11-12, self-use medicines prescribed or purchased under the regular medical system and formally approved by regulators in the country of origin: up to 6 bottles; above 6 bottles, capped at a 3-month supply per dosage (e.g., weekly GLP-1 weight-loss injections: 12 pens for 3 months). Official releases do not specify whether narcotics and psychotropics are covered; reports explicitly note foreign nationals and international students bringing medicines previously used abroad | [korea.kr (MFDS & KCS), 2026-11-12](https://www.korea.kr/news/policyNewsView.do?newsId=148975557); [KCS press release, 2026-11-11](https://m.korea.kr/briefing/pressReleaseView.do?newsId=156788785) |
| Singapore: bringing medication on entry | Medicines requiring no approval and not prohibited: max 3 months' supply, in original packaging with pharmacy label (patient name, drug name, quantity); more than 3 months' supply is not allowed; must carry a copy of the prescription or doctor's letter. Medicines requiring approval (controlled drugs, etc.): apply at least 2 weeks ahead with pharmacy label, prescription or doctor's letter, and photos of the medicine | [HSA](https://www.hsa.gov.sg/travelling-with-medication-and-medical-devices/personal-medications/), updated 2026-10-23 |
| Hong Kong: bringing medication on entry | Reasonable quantities of medicines in personal baggage for personal use are exempt from import/export licences; pages specify no day count. Unlicensed import/export of pharmaceutical products carries a maximum penalty of HK$500,000 fine and 2 years' imprisonment | [GovHK press release, 2023-01-12](https://www.info.gov.hk/gia/general/202301/12/P2023011200422.htm); [2023-01-19](https://www.info.gov.hk/gia/general/202301/19/P2023011900556.htm) |
| Hong Kong: prescription requirements | Import and export of dangerous drugs, antibiotics and Part 1 poisons require a doctor's prescription (per press release; no dedicated Department of Health Drug Office traveller page was found in this check) | [GovHK press release, 2023-01-12](https://www.info.gov.hk/gia/general/202301/12/P2023011200422.htm) |
| Canada: bringing medication on entry | Prescription drugs, OTC drugs and natural health products for personal use: up to 90 days' supply or one course of treatment, whichever is less; must be in original retail packaging or hospital/pharmacy dispensing container labelled with drug name and ingredients. Visitors staying over 3 months may bring in another 90-day supply every 3 months (guidance explicitly includes international students) | [Health Canada: Personal-use health products guidance](https://www.canada.ca/en/health-canada/services/drugs-health-products/compliance-enforcement/importation-exportation/personal-use-health-products-guidance/document.html) |
| Canada: medicines containing controlled substances | Up to 90 days' supply at the usual daily dose; must be prescribed by a licensed practitioner and kept in a pharmacy/medical-facility labelled container; must be declared to customs on entry; may not be mailed in; a doctor's letter is optional. The page does not single out codeine products, directing travellers to check schedules or the drug database | [Health Canada: Controlled substances](https://www.canada.ca/en/health-canada/services/health-concerns/controlled-substances-precursor-chemicals/controlled-substances/compliance-monitoring/travelling-into-and-out-of-canada-with-prescription-medication-containing-controlled-substances.html), 2026-10-01; [travel.gc.ca: Medication](https://travel.gc.ca/en/travelling/health-safety/medication), 2026-08-28 |
| Canada: herbal and traditional Chinese medicines | All food, plant and animal products must be declared, with "medicinal plants" listed among commonly undeclared items; failing to declare can lead to detention of goods, fines up to CA$1,300 or prosecution; inadmissible items may be seized and destroyed; herbal medicines containing CITES species require prior permits; carrying cannabis (including CBD) across the border is illegal without Health Canada authorisation | [CBSA](https://www.cbsa-asfc.gc.ca/services/fpa-apa/regs-eng.html), 2023-01-26; [Environment Canada: CITES](https://www.canada.ca/en/environment-climate-change/services/convention-international-trade-endangered-species/publications/endangered-species-international-traveller.html), 2026-05-13; [travel.gc.ca](https://travel.gc.ca/en/travelling/health-safety/medication) |
| Australia: bringing medication on entry | Traveller's exemption: up to 3 months' personal supply, including controlled drugs such as morphine, oxycodone, methadone, methylphenidate and benzodiazepines; medicinal cannabis is also allowed up to 3 months with a valid prescription (a cannabis card or dispensary receipt does not replace a prescription). Requires valid prescription or doctor's letter, original packaging with dispensing label, and readiness to declare to ABF; codeine-containing medicines require a prescription or doctor's letter regardless of strength. Excluded from the traveller's exemption: abortifacients such as mifepristone, yohimbine, aminophenazone/metamizole-class drugs (analgin), and amygdalin. Mail-in imports fall outside the traveller's exemption under the TGA Personal Importation Scheme | [Office of Drug Control (ODC)](https://www.odc.gov.au/travellers/travelling-or-australia-medicines-and-medical-devices), updated 2026-04-28; [TGA: Travellers](https://www.tga.gov.au/travellers-visitors) (TGA detailed entry rules page not read) |
| Australia: biosecurity declaration | Traditional medicines containing herbal, animal or dried medicinal-fungus ingredients are restricted and must be declared on entry; failing to declare or making a false declaration can draw fines up to A$7,280, visa cancellation and a potential re-entry ban of up to 3 years; declaring truthfully and presenting items incurs no penalty under the *Biosecurity Act* (Study Australia lists up to A$5,500—inconsistent; the Agriculture Department page is treated as authoritative) | [Dept. of Agriculture: Studying in Australia](https://www.agriculture.gov.au/biosecurity-trade/travelling/to-australia/studying-in-australia), updated 2026-10-27; [Study Australia](https://www.studyaustralia.gov.au/en_in/plan-your-move/what-can-i-bring-to-australia) |
| France: bringing medication on entry | Quantity may not exceed personal use. Customs page: capped at prescribed course duration, or 3 months without a prescription (prescription not older than 1 year); non-narcotic courses over 3 months require showing the prescription to customs; narcotics with unspecified duration are capped at 28 days; bringing stimulants or narcotics from outside Schengen requires showing the prescription; ANSM does not issue entry certificates, so the original prescription must be carried; ADHD stimulants, opioids and benzodiazepines have no separate sub-rules and fall under general "narcotics and psychotropics". Note discrepancy: `service-public` (F12329 redirected to F3161, checked 2025-11-24) states differently—non-narcotics up to 3 months without customs requesting a prescription, narcotics up to 3 months (both listed side by side). No official rule found for traditional Chinese or herbal medicines; CITES species (e.g., agarwood) carry separate limits | [Douane: Travelling with medicines](https://www.douane.gouv.fr/demarche/vous-voyagez-avec-des-medicaments); [service-public F3161](https://www.service-public.gouv.fr/particuliers/vosdroits/F3161), checked 2025-11-24; [ANSM](https://ansm.sante.fr/vos-demarches/patient/voyager-avec-mes-medicaments), 2026-05-29; [Douane: CITES](https://www.douane.gouv.fr/demarche/vous-voyagez-avec-des-specimens-proteges-cites) |
| Netherlands: bringing medication on entry | Most medicines may be brought if proven for personal use; medicines under the Opium Act require an official certificate whose type depends on the departure country (travellers are directed to INCB country rules, and legalisation may be needed); medicines must remain in original packaging, and customs may ask for proof of personal use such as a medication passport; mailing or ordering medicines online into the Netherlands is prohibited and subject to customs confiscation without a Ministry of Health (Farmatec) import permit; veterinary medicines cannot be carried. Official pages reviewed did not specify the required English medical certificate or quantity cap when entering from outside Schengen (CAK's Schengen and English certificates apply only to travellers departing from the Netherlands) | [government.nl](https://www.government.nl/topics/medicines/question-and-answer/can-i-take-my-medication-abroad); [Netherlands Worldwide](https://www.netherlandsworldwide.nl/travel-netherlands/taking-medication-netherlands), updated 2026-10-12; [Dutch Customs: Medicines](https://www.douane.nl/en/themes/travel-and-holiday/restricted-prohibited-to-import-or-export/medicines/), updated 2026-11-10; [CAK](https://www.hetcak.nl/regelingen/medicijnen-mee-op-reis) |
| Macao: bringing medication on entry | Customs *Table of Goods for Personal Use or Consumption*: other medicines up to 90 days' therapeutic supply; excess requires Red Channel declaration. Decree-Law No. 34/99/M Art. 9: travellers entering or leaving Macao may carry for personal use substances in Tables I-A, II-B, II-C, III and IV of Law No. 17/2009 (excluding cocaine, cannabis, etc. in Tables I-B, I-C and II-A) up to 30 days' therapeutic supply upon presenting a physician's document stating medical use; without it, health authorities verify need while customs detains the items, seizing them if unconfirmed. No traveller-facing guide from the Pharmaceutical Administration Bureau was found | [Macao Customs: Goods table](https://www.customs.gov.mo/cn/notice_passengers_item3.html), 2026-02-02; [Macao Customs: Declaration](https://www.customs.gov.mo/cn/notice_passengers_item1.html), 2026-02-02; [Decree-Law No. 34/99/M](https://bo.dsaj.gov.mo/bo/i/99/29/declei34_cn.asp) (republished via Law No. 27/2024, checked 2026-12-09); [ISAF: Legislation list](https://www.isaf.gov.mo/legal/decrees) |

### Table A6. Students, twelve destinations: entry and landing (§9.4)

| Region | Status document and format | Post-arrival deadline | Health insurance | Sources |
| --- | --- | --- | --- | --- |
| Germany | Study residence permit (§16b AufenthG). Embassy in China notice (2024-07): visa normally requires local Foreigners' Office consent, ~3 weeks normal processing, apply up to 6 months ahead. Proof of funds typically via blocked account: German Embassy Seoul lists €992/month, `make-it-in-germany` lists €11,904/year (labelled 2025) | Register address within 2 weeks of moving in | Health insurance required to enrol (Bielefeld University) | [Embassy in China notice](https://china.diplo.de/blob/1341652/8530b9e1b8358030d76875b658bcc09c/pdf-merkblatt-natvisum-studium-data.pdf); [Embassy in Seoul](https://seoul.diplo.de/kr-ko/service/06-visaeng/1892116-1892116); [make-it-in-germany](https://www.make-it-in-germany.com/de/studium-ausbildung/studieren-in-deutschland/absolvieren/finanzierung-sichern/print); [Federal Administrative Portal](https://verwaltung.bund.de/leistungsverzeichnis/DE/leistung/99115005104000/herausgeber/TH-354394/region/160510000000); [Bielefeld University](https://www.uni-bielefeld.de/international/come-in/organisation/nach-ankunft/) |
| United Kingdom | Student visa. Physical BRP replaced by eVisa; passport must be linked to UKVI account before arrival. Proof of funds: £1,529/month in London, £1,171/month outside London, up to 9 months (exempt if in the UK on a valid visa for 12 months) | Not listed here | Immigration Health Surcharge (IHS) paid upfront with visa application: £776/year for students | [gov.uk: eVisa](https://www.gov.uk/guidance/online-immigration-status-evisa); [gov.uk: Funds](https://www.gov.uk/student-visa/money); [gov.uk: IHS](https://www.gov.uk/healthcare-immigration-application/how-much-pay) |
| United States | F-1; I-901 SEVIS fee must be paid before visa issuance (`$350` for F visas) | Not listed here | Not listed here | [ICE: I-901](https://ice.gov/sevis/i901) |
| Japan | "Student" status of residence; residence card issued on arrival at selected ports and mailed after address registration at others | Register address at municipality within 14 days of settling | Mandatory National Health Insurance for stays over 3 months; enrol within 14 days (late enrolment triggers back-billing; Meguro Ward, 2025-10-01) | [ISA: Residence card](https://www.moj.go.jp/isa/publications/faq/newimmiact_4_port-city.html); [ISA: Address registration](https://www.moj.go.jp/isa/applications/procedures/nyuukokukanri10_00021.html); [Meguro Ward](https://www.city.meguro.tokyo.jp/kurashi/kokuho/kanyu_dattai/kanyu-gaikoku.html) |
| South Korea | D-2; complete Alien Registration within 90 days of entry; from 2025-01-10 registered foreign nationals aged 14+ may also obtain a mobile Residence Card with the same legal effect as the physical card | Alien Registration within 90 days | First-time D-2 entrants are auto-enrolled in National Health Insurance from Alien Registration date; 2026 monthly student premium listed as KRW 79,310 (Sogang Univ.) and KRW 79,320 (Sungshin Women's Univ.); SNU (2021) notes arrears affect extensions unless under KRW 500,000 | [Ajou University](https://www.ajou.ac.kr/iadmissions/life/visa.do); [MOJ](https://www.moj.go.kr/bbs/immigration/220/591020/artclView.do); [Sogang University](https://oisa.sogang.ac.kr/bbs/oisa/575/227945/artclView.do); [Sungshin Women's University](https://sungshin.ac.kr/bbs/main_eng/4941/152421/artclView.do); [Seoul National University](https://oga.snu.ac.kr/node/144?c=20) |
| Singapore | Student's Pass applied for via ICA SOLAR; enter on In-Principle Approval (IPA) and complete formalities by appointment; digital pass only since 2023-02-27; processing fee `S$45`, issuance fee `S$60`, plus `S$30` if a visa is required | Per IPA and appointment (no uniform day count stated) | Not listed here | [ICA: Formalities & digital pass](https://www.ica.gov.sg/pass/studentpass/collect); [ICA: IHL](https://www.ica.gov.sg/pass/studentpass/ihl) |
| Hong Kong | Student visa or entry permit (Immigration Department) | Register HKID within 30 days of arrival if permitted to stay over 180 days | Not listed here | [HKU: HKID arrangements](https://www.cedars.hku.hk/nonlocal/hkidarrangements.pdf); [HKU: Reasonable cause](https://wp2.cedars.hku.hk/nonlocal/2023/02/27/hong-kong-identity-card/) |
| Canada | Study permit (fee CA$150). In 2026 a Provincial/Territorial Attestation Letter (PAL/TAL) remains required by default, exempting master's and doctoral students at public institutions (not private ones; 2026-02-06). Biometrics generally required on first application; China is on the medical-exam country list (stays >6 months after living there 6 consecutive months in the prior year). Applications from 2026-09-01 require at least CA$23,448/year living funds (excl. tuition and travel). Permit issued at the border using the Letter of Introduction reference number | No post-arrival registration stated on page | Varies by province: BC requires MSP for study permits over 6 months (CA$75/month; waiting period is remainder of arrival month plus 2 months); Ontario OHIP eligibility excludes study-permit holders, and universities mandate commercial UHIP (Univ. of Toronto) | [IRCC: Study permit](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/study-permit.html); [IRCC: PAL/TAL](https://www.canada.ca/en/immigration-refugees-citizenship/corporate/publications-manuals/operational-bulletins-manuals/temporary-residents/study-permits/attestation-letters.html); [IRCC: 2026 exemptions](https://www.canada.ca/en/immigration-refugees-citizenship/corporate/publications-manuals/operational-bulletins-manuals/updates/2026-students-pal-tal.html); [IRCC: Biometrics](https://www.canada.ca/en/immigration-refugees-citizenship/services/biometrics/who-needs-to-give.html); [IRCC: Medical exam countries](https://www.canada.ca/en/immigration-refugees-citizenship/services/application/medical-police/medical-exams/requirements-temporary-residents/country-requirements.html); [IRCC: Funds](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/study-permit/get-documents/financial-support.html); [IRCC: Arrival](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/study-permit/prepare-arrival.html); [BC: International student health fee](https://www2.gov.bc.ca/gov/content/health/accessing-health-care/health-fee-international-students); [Ontario: OHIP](https://www.ontario.ca/page/apply-ohip-and-get-health-card); [Univ. of Toronto: UHIP](https://internationalexperience.utoronto.ca/internatioan-student-services/university-health-insurance-plan-uhip) |
| Australia | Student visa (subclass 500): generally requires a Confirmation of Enrolment (CoE) still valid at decision, plus OSHC; under legislative instrument LIN 19/198, living funds are A$29,710/year for the primary applicant; medical exams may be taken pre-lodgement; mainland China is not listed for the Australian Immi App, and applicants whose visa numbers do not start with AUI attend an Australian Biometric Collection Centre (ABCC) | Depending on visa and course, may need to give residential address to school within 7 days of arrival | Maintaining OSHC throughout the visa is a mandatory condition; covers hospital, medical, ambulance and limited pharmaceuticals, generally excluding dental, optical and physiotherapy; no waiting period for emergency treatment | [Study Australia: Subclass 500](https://www.studyaustralia.gov.au/en/plan-your-move/your-guide-to-visas/student-visa-subclass-500); [LIN 19/198](https://www.legislation.gov.au/F2019L01366/2024-05-10/2024-05-10/text/original/epub/OEBPS/document_1/document_1.html); [Home Affairs: Health exams](https://immi.homeaffairs.gov.au/help-support/meeting-our-requirements/health/when-to-have-health-examinations); [Home Affairs: Immi App](https://immi.homeaffairs.gov.au/help-support/meeting-our-requirements/biometrics/australian-immi-app); [Study Australia: Visa FAQ](https://www.studyaustralia.gov.au/english/latest-travel-and-visa-advice/updates/frequently-asked-visa-questions); [privatehealth.gov.au: OSHC](https://privatehealth.gov.au/health_insurance/overseas/overseas_student_health_cover.htm); [Dept. of Health OSHC fact sheet (PDF)](https://www.health.gov.au/sites/default/files/2026-08/overseas-student-health-cover-oshc-fact-sheet.pdf) |
| France | Long-stay student visa acting as residence permit (VLS-TS *étudiant*); Chinese students apply via the *Études en France* procedure (`service-public` lists 72 countries, Campus France lists 75 countries and territories—inconsistent) | Validate VLS-TS online via ANEF within 3 months of arrival (€100 fee) | Non-European students register for free, mandatory social security at `etudiant-etranger.ameli.fr` with residence permit and full birth certificate; a provisional number is issued first; complementary *mutuelle* is optional | [service-public F2231](https://www.service-public.gouv.fr/particuliers/vosdroits/F2231?lang=fr); [Campus France](https://www.campusfrance.org/en/application-etudes-en-france-procedure); [service-public: Validation portal](https://www.service-public.gouv.fr/particuliers/vosdroits/R52684?lang=en); [service-public F675](https://www.service-public.gouv.fr/particuliers/vosdroits/F675?lang=fr); [etudiant.gouv](https://www.etudiant.gouv.fr/fr/la-securite-sociale-pour-les-etudiants-internationaux-217); [ameli](https://www.ameli.fr/assure/droits-demarches/etudes-stages/etudiant/vous-venez-etudier-en-france) |
| Netherlands | Residence permit can be applied for only by the university (IND-recognised sponsor); upon approval, collect the MVV at a Dutch mission, enter the country, and collect the residence card at an IND desk once notified (IND, updated 2026-09-21) | Stays over 4 months: register at municipality within 5 days of arrival (issues BSN) | Students coming solely to study are usually not covered by the Long-Term Care Act (Wlz); those taking paid work alongside study may be covered and must then take out Dutch basic health insurance within 4 months of arrival at the latest | [IND: Study residence permit](https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education); [IND: After positive decision](https://ind.nl/en/positive-decision-on-residence-permit-what-should-i-still-do); [government.nl: Registration](https://www.government.nl/topics/personal-data/question-and-answer/when-should-i-register-with-the-personal-records-database-as-a-resident); [SVB: Students & Wlz](https://www.svb.nl/en/the-wlz-scheme/insurance-under-the-wlz-scheme/you-are-a-student-or-doing-an-internship); [government.nl: Health insurance](https://www.government.nl/themes/family-health-and-care/health-insurance/question-and-answer/health-insurance/when-do-i-need-to-take-out-health-insurance-if-i-come-to-live-in-the-netherlands) |
| Macao | Mainland side: Exit-Entry Permit for Travelling to and from Hong Kong and Macao plus Stay (D) endorsement, presenting DSEDJ's *Confirmation of Admission*, issued for multiple entries matching approved study duration; renewed with enrolment proof; nationwide processing since 2023-05-15 (NIA). Note: DSEDJ's page still states "apply at household-registration public security bureau" and "1-year multiple entry", diverging from NIA | Apply at PSP within permitted initial stay (max 90 days) for a free Special Authorization to Stay for Non-local Students. Under Admin. Reg. No. 38/2021 Art. 20 and PSP page (2026-06-24), validity runs to course completion, subject to Law No. 16/2021 Art. 20(2) and Admin. Reg. No. 38/2021 Art. 4 requiring remaining document validity > intended stay + 90 days (equivalent to the shorter of course end or document expiry minus 90 days). Law No. 16/2021 Art. 28(3)(1) and PSP general entry page (`gov.mo` PS-1474b, updated 2026-11-20) exempt PRC-issued travel permits from that restriction, though the student-permit page (PS-1479a) does not list mainland permits separately and whether practice deducts 90 days for student permits remains to be verified. Upon ceasing study, cancel the permit promptly at PSP and depart within the deadline given | Non-local students pay for public hospital visits; universities offer student medical insurance starting from MOP 120/year (DSEDJ) | [NIA: Macao stay endorsement](https://www.nia.gov.cn/n741445/n741604/n1787214/c1817874/content.html); [NIA: Nationwide processing](https://www.nia.gov.cn/n794014/n1050181/n1050484/c1579923/content.html); [DSEDJ: Immigration process](https://portal.dsedj.gov.mo/webdsejspace/site/studyinmacau/en/mainland-student-area/immigration-process.html); [gov.mo: PS-1479](https://www.gov.mo/zh-hant/services/ps-1479/ps-1479a/); [Law No. 16/2021](https://bo.dsaj.gov.mo/bo/i/2021/33/lei16_cn.asp); [Admin. Reg. No. 38/2021](https://bo.dsaj.gov.mo/bo/i/2021/45/regadm38_cn.asp); [DSEDJ: Life information](https://portal.dsedj.gov.mo/webdsejspace/site/studyinmacau/tc/life-information.html); [gov.mo: PS-1474b](https://www.gov.mo/zh-hant/services/ps-1474/ps-1474b/) |

### Table A7. Students, twelve destinations: work during study and after graduation (§9.4)

| Region | Work during study | Post-graduation stay | Sources |
| --- | --- | --- | --- |
| Germany | 140 full days or 280 half days per calendar year without Federal Employment Agency consent; up to 4 hours/day counts as a half day (Munich); campus student assistantships (*HiWi*) do not count toward the cap (FAU) | Job-seeker residence permit up to 18 months (§20 AufenthG); Federal Administrative Portal lists an online application entry | [make-it-in-germany](https://www.make-it-in-germany.com/de/studium-ausbildung/studieren-in-deutschland/arbeit); [City of Munich](https://stadt.muenchen.de/infos/studium-arbeiten-aufenthaltsrecht.html?lang=en); [FAU](https://fau.eu/study/from-abroad/important-information/employment-and-placements); [§20 AufenthG](https://www.gesetze-im-internet.de/aufenthg_2004/__20.html); [Federal Administrative Portal](https://verwaltung.bund.de/leistungsverzeichnis/de/leistung/99010020001019) |
| United Kingdom | Max 20 hours/week during term on degree courses (UKCISA); a week runs Monday to Sunday (University of Greenwich citing UKVI) | Graduate visa: 18 months for bachelor's and master's applications submitted from 2027-01-01 (2 years if submitted earlier); 3 years for PhD | [UKCISA](https://ukcisa.org.uk/information--advice/working/student-work); [University of Greenwich](https://www.gre.ac.uk/visa/during-your-studies/working-in-the-uk-during-your-study.html); [gov.uk: Graduate visa](https://www.gov.uk/graduate-visa) |
| United States | On-campus employment up to 20 hours/week during term | OPT up to 12 months; STEM degrees eligible for a 24-month extension | [Study in the States](https://studyinthestates.dhs.gov/students/working); [USCIS: OPT](https://uscis.gov/node/50597); [Stanford: STEM OPT](https://bechtel.stanford.edu/navigate-international-life/employment/f-1-student-employment/optional-practical-training-opt/stem) |
| Japan | Up to 28 hours/week with Permission to Engage in Activity Other Than That Permitted, and up to 8 hours/day during long breaks; exceeding limits can lead to deportation or renewal refusal; new entrants may apply at the port of entry | With university recommendation, change to "Designated Activities" for job hunting (6 months, renewable once = 1 year total) | [ISA: Part-time work](https://www.moj.go.jp/isa/applications/resources/nyuukokukanri07_00159.html); [ISA: Port application](https://www.moj.go.jp/isa/publications/faq/newimmiact_4_port-city.html); [ISA: Post-graduation](https://www.moj.go.jp/isa/applications/resources/nyukan_nyukan84.html) |
| South Korea | Requires prior part-time work permit, tiered by programme, year and Korean proficiency. Third-party summary of MOJ 2026-09-18 manual: 10 hrs/week weekdays (associate/bachelor's) or 15 hrs (master's/PhD) below Korean threshold, rising to 25 or 30 hrs once met, with unlimited weekends and vacations | D-10 job-seeking: `korea.kr` (2025-12-03) states the cap rose from 2 years (6-month extensions) to 3 years (1-year extensions); MOJ release (2026-10-07) states tiering between 1 and 3 years by Korean proficiency and job-search readiness | [EasyLaw](https://www.easylaw.go.kr/CSA/template/hwp/csm/2853/3-6-1-6/parsed/content.view.html); [seoulstart (third-party)](https://seoulstart.com/ko/guides/part-time-work-student-visa-korea-guide); [korea.kr](https://www.korea.kr/multi/visualNewsView.do?newsId=148955764); [MOJ](https://www.moj.go.kr/bbs/moj/182/500463/download.do) |
| Singapore | Full-time students at MOM-listed institutions may work up to 16 hours/week during term without a work pass | Graduates of higher-learning institutions may apply for a 1-year non-renewable Long-Term Visit Pass (LTVP) to look for work; LTVP does not confer work rights (a separate work pass is required) | [MOM](https://www.mom.gov.sg/passes-and-permits/work-pass-exemption-for-foreign-students); [ICA AskGov](https://ask.gov.sg/ica/questions/clos83fvp01ht5k0w2hqby2ji); [SMU](https://careerservices.smu.edu.sg/postgraduate/working-singapore-after-graduation) |
| Hong Kong | Full-time non-local postgraduates (since 2023-11) and undergraduates (since 2024-11) hold a temporary exemption lifting hour and location limits on part-time work; the government announced a 2025 review, and a LegCo reply (2025-06-18) reported nearly 150,000 No Objection Letters issued (review outcome not found) | IANG: graduates applying within 6 months receive 24 months' unconditional stay, available online; a LegCo reply (2025-06-11) notes the current "2+3+3"-year extension pattern | [GovHK press release](https://www.info.gov.hk/gia/general/202410/18/P2024101800482.htm); [LegCo reply](https://www.info.gov.hk/gia/general/202506/18/P2025061800346.htm); [ImmD: IANG](https://www.immd.gov.hk/eng/services/visas/IANG.html); [CityU](https://www.cityu.edu.hk/admo/immigration-arrangements-non-local-graduates-iang); [GovHK: Online IANG](https://www.gov.hk/en/residents/immigration/nonpermanent/applyiang/npr.htm); [LegCo reply: 2+3+3](https://www.info.gov.hk/gia/general/202506/11/P2025061100456.htm) |
| Canada | Off-campus work up to 24 hours/week during academic sessions, unlimited during scheduled breaks (IRCC, 2026-04-15); requires a SIN and work authorisation on the study permit (temporary-resident SINs start with 9, expire with the permit, free) | Post-Graduation Work Permit (PGWP): graduation alone does not guarantee eligibility—the programme must be PGWP-eligible, at least 8 months (900 hours in Quebec), full-time every term except the final term; apply within 180 days of graduation confirmation while the study permit was valid during that window. From 2024-11-01, bachelor's, master's and doctoral graduates must submit language test scores (CLB 7 English or NCLC 7 French across all four skills), with no field-of-study restriction for those three degrees. Duration: master's (from 2024-02-15) of ≥8 months qualify for 3 years even if under 2 years; other programmes 8 months to <2 years match programme length, ≥2 years get 3 years; issued once in a lifetime; never exceeds passport validity (renew passport and apply on paper to extend; IRCC about 2026-03-09, eligibility 2026-06-24) | [IRCC: Off-campus work](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/work/work-off-campus.html); [ESDC: Temporary-resident SIN](https://www.canada.ca/en/employment-social-development/services/sin/temporary-residents.html); [ESDC: Apply for SIN](https://www.canada.ca/en/employment-social-development/services/sin/apply.html); [IRCC: PGWP about](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/work/after-graduation/about.html); [IRCC: PGWP eligibility](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/work/after-graduation/eligibility.html) |
| Australia | Max 48 hours per fortnight during sessions, unlimited in breaks, unlimited for research master's and PhD once commenced; free online TFN application while in Australia on a work-permitted visa | Temporary Graduate visa (subclass 485): age 35 or under at application (with exceptions), held a student visa in the past 6 months, recent CRICOS-registered qualification; stream cannot be changed after lodgement. Degree graduates use the Post-Higher Education Work stream (apply onshore with health insurance, AFP police-check receipt and English proof; generally 2–3 years by degree); diploma/vocational graduates use Post-Vocational Education Work (up to 18 months, tied to skilled occupation list); regional graduates/residents may apply for Second Post-Higher Education Work (1–2 years). Fee from A$5,750 (second stream from A$2,265), plus Onshore Application Charge from 2026-11-28; dependant rules changed 2026-11-13 (Home Affairs, updated 2026-11-28) | [Study Australia: Subclass 500](https://www.studyaustralia.gov.au/en/plan-your-move/your-guide-to-visas/student-visa-subclass-500); [ATO: TFN](https://www.ato.gov.au/individuals-and-families/tax-file-number/apply-for-a-tfn/foreign-passport-holders-permanent-migrants-and-temporary-visitors-tfn-application); [Home Affairs: Subclass 485](https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/temporary-graduate-485); [Home Affairs: Post-Higher Education Work](https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/temporary-graduate-485/post-higher-education-work) |
| France | Max 964 hours/year (60% of statutory annual hours), counted from residence-card issuance or VLS-TS validation (checked 2025-10-07) | Job-search or business-creation permit (*carte de séjour* / VLS-TS *« recherche d'emploi ou création d'entreprise »*): for graduates of at least a master's or equivalent in France (incl. *licence pro*, *Mastère Spécialisé*, CGE-accredited MSc) graduated within 12 months, still holding a student card and health insurance—apply at the prefecture within 2 months before card expiry (or from abroad within 4 years of graduation if already returned home). Valid 1 year; permits employment without an employer work permit if the job matches the degree and gross monthly salary exceeds €2,846.02, lifting the 964-hour cap. Initial onshore fee: €150 tax stamp (€50 + €100). France holds bilateral mobility agreements with 12 countries, and **China is not among them**, so mainland students use this permit (`service-public`, checked 2026-12-01; Interior Ministry agreements page, read 2026-12-09) | [service-public F2713](https://www.service-public.gouv.fr/particuliers/vosdroits/F2713?lang=fr); [service-public F17319](https://www.service-public.gouv.fr/particuliers/vosdroits/F17319?lang=fr); [demarche.numerique.gouv.fr: APS](https://demarche.numerique.gouv.fr/commencer/apsfinetudes); [Interior Ministry: Bilateral mobility agreements](https://www.immigration.interieur.gouv.fr/limmigration-en-france/accords-internationaux/accords-bilateraux-en-matiere-de-mobilite-professionnelle) |
| Netherlands | Employer must obtain a work permit (TWV) first; then max 16 hours/week, or full-time in June, July and August; academic progress requires at least 50% of credits per year | Orientation year for highly educated persons (*zoekjaar hoogopgeleiden*): open to graduates in the Netherlands, graduates of top foreign universities and researchers in the Netherlands; apply within 3 years of graduation, PhD or research completion (allowing a return home first). Valid up to 1 year, non-renewable; unrestricted employment without TWV; lower salary threshold when switching to a highly skilled migrant (*kennismigrant*) permit during the orientation year (`government.nl`; `business.gov.nl`). Application fee €254 for both initial application and change of purpose (IND fee schedule adjusted annually on 1 January; year unmarked, figure read 2026-12-09) | [IND: Study residence permit](https://ind.nl/en/residence-permits/study/student-residence-permit-for-university-or-higher-professional-education); [government.nl: Orientation year](https://www.government.nl/themes/migration-and-travel/immigration-to-the-netherlands/options-for-entrepreneurs-and-employees-from-abroad/orientation-year-highly-educated-persons); [business.gov.nl: Orientation year](https://business.gov.nl/coming-to-the-netherlands/permits-and-visa/residence-permit-for-orientation-year/); [IND: Orientation year (updated 2026-10-07)](https://ind.nl/en/residence-permits/work/residence-permit-for-orientation-year); [IND: Fees](https://ind.nl/en/fees-costs-of-an-application) |
| Macao | *Regulation on the Prohibition of Illegal Work*: working for another without a permit is illegal, even without pay; no specific guidance found for non-local student part-time work or internships | No post-graduation job-seeker permit found. `gov.mo` (updated 2026-06-24) states the student stay permit runs to course completion; upon leaving university, cancel promptly at the PSP Residence and Stay Affairs Department and depart within the deadline set, or face overstay under Law No. 16/2021. Two employer-sponsored pathways exist: (1) **Non-resident worker**: an employer unable to hire suitable or sufficient local workers applies to the Labour Affairs Bureau (DSAL), with degree-holders or experienced applicants under "skilled non-resident worker" (`gov.mo` PS-1399, PS-1400, updated 2026-09-30), followed by a Non-resident Worker's Identification Card via PSP (`gov.mo` PS-1477, updated 2026-07-13); (2) **Talent Recruitment** (Law No. 7/2023): High-end Professionals Programme requires age ≥21, 150/300 points and a local job offer/commitment in a shortage role meeting pay thresholds; 2024–2026 Macao degree holders in specified disciplines submit GPA and internships score points, so fresh graduates may apply. Phase 3 ran 2025-12-02 to 2026-12-01 and has closed, with the next phase unannounced (Talent Development Committee guide 2025-12; press release 2025-12-09) | [Admin. Reg. No. 17/2004 (PDF)](https://images.io.gov.mo//bo/i/2004/24/rega-17-2004.pdf); [gov.mo: PS-1479](https://www.gov.mo/zh-hant/services/ps-1479/ps-1479a/); [gov.mo: PS-1399](https://www.gov.mo/zh-hant/services/ps-1399/); [gov.mo: PS-1400](https://www.gov.mo/zh-hant/services/ps-1400/); [gov.mo: PS-1477](https://www.gov.mo/zh-hant/services/ps-1477/); [Talent Development Committee: Phase 3](https://www.cdqq.gov.mo/zh-hant/3rdtrp/); [Application guide (PDF)](https://trplatform.cdqq.gov.mo/static/2025/12/1/c79b2d21-3fcd-4a54-ba7e-c27c593cc2c5.pdf) |

### Table A8. Students, twelve destinations: lost documents and emergencies (§9.4)

| Region | Emergency numbers | Lost passport (embassy/consulate pages) | Lost or expired residence document | Sources |
| --- | --- | --- | --- | --- |
| Germany | 112 (fire, EMS, pan-EU, free); 110 police (noted on BBK emergency-fax page) | Report to local police and obtain a police report (may be needed at borders or for reissuance); applying voids the old passport—even if found, do not use it, return to embassy for cancellation (Embassy, 2023-09-21) | Lost/stolen electronic residence card (eAT): report to police; notify Foreigners' Office in writing, by email, by phone or in person; if online eID was enabled, call 116 116 to block it (Berlin). Munich: reorder within 14 days, up to 12 weeks production, €18 domestic-only interim certificate issued meanwhile; a recovered reported card may remain flagged in international alert databases | [BBK: Emergency calls](https://www.bbk.bund.de/DE/Warnung-Vorsorge/Vorsorge/Gesundheit-und-Hygiene/Erste-Hilfe-und-Notruf/erste-hilfe-und-notruf_node.html); [Chinese Embassy in Germany](https://de.china-embassy.gov.cn/lsfw/hzsw/201812/t20181231_3124895.htm); [Berlin: Lost eAT](https://service.berlin.de/dienstleistung/326802/en/); [Munich Foreigners' Office](https://stadt.muenchen.de/service/en-GB/info/auslanderbehorde/10385990/) |
| United Kingdom | 999; 112 also works in the UK (`gov.uk`, updated 2025-04-01) | Report immediately to UK police, then apply for replacement; never falsely report a passport lost to obtain a Travel Document (missions, 2025-12-25). Replacement £14, no express service (Embassy, 2026-06-09) | No physical card: status is an eVisa in the UKVI account. Update new passport details in the account before travelling; details cannot be changed while a visa application is pending | [gov.uk: 999 & 112](https://www.gov.uk/guidance/999-and-112-the-uks-national-emergency-numbers); [Chinese missions in UK notice](https://gb.china-embassy.gov.cn/zytz/202512/t20251226_11787454.htm); [Chinese Embassy in UK: Replacement](https://gb.china-embassy.gov.cn/lsfw_137163/lszj/hzlxz/sbhzlxzxz/sbhzxz/202412/t20241218_11498163.htm); [gov.uk: Update UKVI account](https://www.gov.uk/update-uk-visas-immigration-account-details) |
| United States | 911; works on phones without a service plan (no location transmitted, no callback if disconnected); SMS available in some areas, call if possible (`911.gov`, updated 2023-03-08) | Apply via "China Consular" app; irreversible upon submission and immediately voids old passport; `$18`/person plus `$5` mailing fee (Embassy, 2026-10-08) | Contact your school's DSO first. If a visa stamp is lost, you may continue studying until the date on Form I-94, but report the loss to the issuing post (Study in the States, 2015-01-29). The DSO reprints Form I-20 in SEVIS while Initial or Active (for damaged, lost, stolen, travel or updated records; retain all previously issued I-20s; Study in the States, updated 2026-07-27). Retrieve lost I-94 via CBP website or file Form I-102 (attach police report if stolen; USCIS) | [911.gov](https://www.911.gov/calling-911/frequently-asked-questions/); [Chinese Embassy in US](https://us.china-embassy.gov.cn/chn/lsfw/zj/hzlxz/202204/t20220416_10668741.htm); [Study in the States: Lost documents](https://studyinthestates.dhs.gov/2015/01/i-lost-important-immigration-document-what-do-i-do-now); [Study in the States: Reprint I-20](https://studyinthestates.dhs.gov/sevis-help-hub/student-records/certificates-of-eligibility/reprint-form-i-20); [USCIS: I-102](https://www.uscis.gov/i-102) |
| Japan | 110 (police); 119 (fire, EMS—three-way multilingual telephone interpretation available for foreign callers); `#9110` non-emergency police | If found while the app shows "initial review", the order may be cancelled and the old passport remains valid; once in secondary review or submitted at the mission, it can no longer be used; Travel Document available for urgent return (Embassy, 2025-07-29) | Lost residence card: apply for reissuance at local ISA within 14 days of learning of the loss (or of re-entry if learned abroad); report to police first and bring receipt number; free, issued same day in principle, no mail; failing to apply carries up to 1 year imprisonment or a ¥200,000 fine | [National Police Agency](https://www.npa.go.jp/goiken_index.html); [FDMA: Multilingual 119](https://www.fdma.go.jp/mission/enrichment/gaikokujin_syougaisya_torikumi/sanshakan-douji-tsuuyaku.html); [Chinese Embassy in Japan](https://jp.china-embassy.gov.cn/lsfw_0/zjfw_138408/zhjfw1/202507/t20250729_11679056.htm); [ISA: Reissue residence card](https://www.moj.go.jp/isa/applications/procedures/nyuukokukanri10_00010.html) |
| South Korea | 112 (crime); 119 (fire, rescue, EMS); 110 non-emergency government info (`korea.kr`, 2022-10-11) | Passport cannot be separated from its holder: apply in Korea, never have relatives in China apply and mail it; cancellable during "initial review"; Travel Document available for urgent return (Embassy, 2025-06-27) | Lost Alien Registration Card: report online via HiKorea to prevent misuse (MOJ, 2023-07-31); reissuance fee rose from KRW 30,000 to KRW 35,000 on 2025-01-01 (MOJ notice, 2024-12). Statutory deadline: none—neither Enforcement Decree Art. 42 (effective 2026-12-03) nor Enforcement Rule Art. 48 (effective 2026-10-23) sets a reissuance deadline; the "14 days" figure circulated online comes from lifestyle sites rather than statute, and HiKorea's 15-day rule (2021-04-13) covers changes of name or nationality | [korea.kr: 119·112·110](https://www.korea.kr/news/policyNewsView.do?newsId=148906821); [Chinese Embassy in South Korea](https://kr.china-embassy.gov.cn/chn/lsfw/hzlxzyw/lszj/202506/t20250627_11660230.htm); [MOJ: Online loss report](https://www.immigration.go.kr/bbs/immigration/47/574786/artclView.do); [MOJ: Fees](https://www.immigration.go.kr/bbs/immigration/47/590299/artclView.do?layout=unknown); [Enforcement Decree Art. 42](https://www.law.go.kr/법령/출입국관리법시행령/제42조); [Enforcement Rule](https://www.law.go.kr/법령/출입국관리법시행규칙) |
| Singapore | 999 police; SMS 70999 (Singapore Police Force) | Cancellable during "initial review"; unusable once in secondary review or submitted at the mission (Embassy, 2026-09-18) | ICA: report a lost foreign passport immediately at any police station, apply to the embassy with the police report, and update new passport details with ICA upon receipt (ICA, 2026-11-25). Because Student's Passes are digital-only since 2023-02-27, physical card loss rules no longer apply | [Singapore Police Force](https://www.police.gov.sg/Contact-Us); [Chinese Embassy in Singapore](https://sg.china-embassy.gov.cn/lsfw_0/lszj/zghz1/hzlxzcjwd/202511/t20251103_11746154.htm); [ICA: Loss of foreign passport](https://www.ica.gov.sg/information-and-e-services/identity-card-and-passport/foreign-passport/loss-of-foreign-passport) |
| Hong Kong | 999 (police, fire, ambulance); SMS 992 for speech- or hearing-impaired callers (GovHK, reviewed 2025-04) | Mainland students typically hold an Exit-Entry Permit. ImmD (2026-06-02): mainland residents studying/working in HK who lose their permit may apply for endorsement transfer without first getting a new permit upon showing a police loss report (usually same day), receiving an e-Visa transfer and replacement recommendation letter (exact fee combination unverified). Enrolled mainland students (ImmD Study FAQ Q44, 2025-05-30) bring HKID, police loss report and school letter to the Quality Migrants and Mainland Residents Section for a verification letter and e-Visa transfer, then replace permit and endorsement at CTS. CTS HK (2026): (1) 3-month single-entry Exit-Entry Permit (temporary): normal 3 working days HK$300, express 2 working days HK$450 (valid mainland ID required—note CTS's general acceptance page marks express as "—", an unresolved discrepancy), special referral approval +HK$200 (police loss report not listed on checklist; border exit verification unstated); (2) full permit replacement with Stay (D) endorsement: online appointment plus police report (and ImmD confirmation/reissue if landing slip lost), 10 working days HK$250 permit only (7 working days for endorsement; HK$370–610 with endorsement extension; +HK$200 referral; +HK$50 local courier) | Lost HKID: apply for replacement at any Registration of Persons Office within 14 days (walk-ins accepted if urgent); police report generally not required; old card is invalidated upon reporting and must be surrendered to a Registration of Persons Office or police station if found (ImmD; GovHK) | [GovHK: Emergency](https://www.gov.hk/en/nonresidents/visitinghk/usefulinfo/emergency.htm); [ImmD: Transfer of endorsement](https://www.immd.gov.hk/hkt/services/estoe.html); [CTS: Lost permit temporary pass](https://www.ctshk.com/mep/zh/ch-losthkvisa/); [CTS: Temporary pass general guide](https://www.ctshk.com/mep/zh/ch-chinapermitemp/); [CTS: Permit replacement & endorsement](https://www.ctshk.com/mep/zh/ch-hkmcworkingvisa/); [ImmD: Replace HKID](https://www.immd.gov.hk/eng/services/hkid/reg_replace.html); [GovHK: Lost HKID](https://www.gov.hk/en/residents/immigration/others/loseid.htm); [ImmD: Study FAQ](https://www.immd.gov.hk/hkt/faq/imm-policy-study.html) |
| Canada | 9-1-1; works on phones without a service plan | Ages 16+ must give fingerprints in person at the mission; fee CA$23, no express service; police report not mentioned (Embassy) | Lost or stolen study permit requires a replacement application and fee; applying to extend before expiry preserves status while awaiting a decision, whereas applying after expiry loses student status and requires restoration (no classes allowed until restored) | [CRTC: 9-1-1](https://crtc.gc.ca/eng/phone/911/can.htm); [Chinese Embassy in Canada](https://ca.china-embassy.gov.cn/lsyw/lszj/hzlxz00/202309/t20230916_11143961.htm); [IRCC Help Centre](https://www.ircc.canada.ca/english/helpcentre/answer.asp?qnum=491&top=15); [IRCC: Expired study permit](https://www.canada.ca/en/immigration-refugees-citizenship/services/study-canada/extend-study-permit/expired-permit.html) |
| Australia | 000; 112 is a mobile backup number with no priority over 000; no SMS emergency | Apply at the mission serving one's residence district; no mail or proxy applications (older page, 2013-09-27) | Update new passport details in ImmiAccount (visa typically links within 3 working days); check status and conditions via VEVO; remaining without a valid visa is unlawful, and departing more than 28 days past expiry risks up to a 3-year re-entry ban | [triplezero.gov.au](https://www.triplezero.gov.au/triple-zero/other-emergency-numbers); [Chinese Embassy in Australia](https://au.china-embassy.gov.cn/lsfw/hzlxz/blhzlxzxz/201309/t20130927_983936.htm); [Home Affairs: Passport details](https://immi.homeaffairs.gov.au/change-in-situation/passport-details); [Home Affairs: VEVO](https://immi.homeaffairs.gov.au/visas/already-have-a-visa/check-visa-details-and-conditions/check-conditions-online); [Home Affairs: No valid visa](https://immi.homeaffairs.gov.au/visas/visa-about-to-expire/if-you-dont-have-a-valid-visa) |
| France | 112; EMS 15, police 17, fire 18 | Submit a written explanation of loss, theft or damage when applying for passport replacement (Embassy, 2025-07-16) | Lost residence card is replaced online with a loss declaration and tax stamp; the page does not state what to do if an unexchanged VLS-TS is lost | [Chinese Embassy in France: Emergency](https://fr.china-embassy.gov.cn/chn/zgzfg/zgsg/lsqwc/lsbhyxz/202507/t20250716_11671925.htm); [Chinese Embassy in France: Passports](https://fr.china-embassy.gov.cn/chn/zgzfg/zgsg/lsqwc/hzlxz_144885/202507/t20250716_11671909.htm); [service-public F21032](https://www.service-public.gouv.fr/particuliers/vosdroits/F21032?lang=fr) |
| Netherlands | 112; non-emergency police `0900-8844` | Email rather than calling the consular protection line for routine document queries (Embassy, 2024-08-06) | Lost residence card: file a police report first and attach it to a replacement application submitted online via DigiD or by post; losing the card abroad may prevent direct return—check whether a return visa is required | [Dutch Police](https://www.politie.nl/en/information/i-am-on-holiday-in-the-netherlands-and-i-want-to-inform-the-police.html); [Chinese Embassy in Netherlands, 2026-08-26](https://nl.china-embassy.gov.cn/chn/ls/202608/t20260826_12010952.htm); [Chinese Embassy in Netherlands, 2024-08-06](https://nl.china-embassy.gov.cn/chn/ls/202408/t20240806_11466998.htm); [IND: Lost or stolen residence permit](https://ind.nl/en/replace-extend-renew-and-change/residence-permit-lost-or-stolen) |
| Macao | 999, 993, 110 or 112 | See "Home-country side" above | After replacing the travel permit used in the original application, update details and collect a new stay slip at the PSP Stay Subdivision within the current permitted stay; remaining past expiry or revocation counts as illegal overstay (`gov.mo`, 2026-06-24) | [DSEDJ: Life information](https://portal.dsedj.gov.mo/webdsejspace/site/studyinmacau/tc/life-information.html); [gov.mo: PS-1479](https://www.gov.mo/zh-hant/services/ps-1479/ps-1479a/) |
