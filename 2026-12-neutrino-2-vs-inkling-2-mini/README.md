# Neutrino-2 vs a 2-bit Inkling 2 Mini on a fanless MacBook Air

**Neutrino-2 is quicker and uses less memory. The larger 2-bit Inkling 2 Mini got more questions right (39 vs 34 out of 50), but it sometimes gets stuck and never answers.**

![Summary of results](images/01-summary.png)

Both are compressed versions of the same 26.4B reasoning model, Inkling 2 Mini. I wanted to know which one is more useful for DevOps and security work on a 16 GB laptop with no fan.

## What I tested

| | Neutrino-2 | Inkling 2 Mini, 2-bit |
|---|---|---|
| Model | [FermionResearch/Neutrino-2](https://huggingface.co/FermionResearch/Neutrino-2) | [AtomicChat/Inkling-2-Mini-Uncensored-GGUF](https://huggingface.co/AtomicChat/Inkling-2-Mini-Uncensored-GGUF), `AD-IQ2_M` |
| Size | 4.8 GB | 8.7 GB |
| Runs on | Fermion's own runtime, 0.3.37 | [Splash](https://github.com/incoai/splash) 1.9.1 |

Laptop: MacBook Air, M5, 16 GB, macOS 26.6.

## Speed

![Speed results](images/03-speed.png)

- **Writing:** Neutrino-2 averaged 52–55 tokens/s across code, DevOps and security answers. Inkling averaged 45–47.
- **Reading:** Neutrino-2 took 94 s to start answering about a 25,700-token log. Inkling took 55 s. Both found the one suspicious line.
- **Against the published figure:** Fermion reports 102 tokens/s on structured output and 80 on maths, on the same kind of laptop. I didn't test those tasks, and I didn't see those speeds on mine.

## Accuracy

I used 50 questions: 20 easy, 20 medium to hard, and 10 extremely hard. They cover subnets, Kubernetes, Prometheus, Windows event IDs, CWE and MITRE ATT&CK IDs, CVSS, encoding and shell behaviour. The models had no tools.

![Quiz scores](images/02-quiz.png)

| Model | Effort | Easy | Medium to hard | Extremely hard | Total | Time |
|---|---|---|---|---|---|---|
| Neutrino-2 | low | 20/20 | 9/20 | 5/10 | **34/50** | 9 min |
| Neutrino-2 | medium | 19/20 | 9/20 | 5/10 | **33/50** | 15 min |
| Neutrino-2 | high | 20/20 | 10/20 | 4/10 | **34/50** | 17 min |
| Inkling, 2-bit | low | 20/20 | 13/20 | 6/10 | **39/50** | 23 min |

**More thinking didn't help Neutrino-2.** It took up to twice as long for the same score.

**They fail differently.** Neutrino-2 always answered, even when it was wrong. In 7 of Inkling's 11 misses, it hit the 6,000-token limit without giving an answer.

I stopped Inkling's `medium` and `high` rounds early, so they aren't in the table. On the 26 questions all its rounds reached, it scored 24 on low, 24 on medium and 23 on high.

## The answer that got stuck

![Inkling counting through CWE numbers](images/04-stuck.png)

On `high`, I raised Inkling's limit to 32,000 tokens so it had room to finish. On an easy question it recalled the right answer almost at once, decided to double-check, and counted through CWE numbers until it ran out of tokens 8½ minutes later.

A bigger limit doesn't fix that. Splash has a `--thinking-token-budget` option that might, but I haven't tested it.

## What did help: looking things up

I asked Neutrino-2 for six MITRE ATT&CK technique IDs. Then I asked again through the [Pi](https://www.npmjs.com/package/@earendil-works/pi-coding-agent) agent, with a text file of all 706 techniques that it could search.

| | Correct |
|---|---|
| From memory | 0 of 6 |
| With the file | **6 of 6**, about 7 s each |

A small model doesn't need to remember every ID if it can search for them.

## Which one I'd use

- **Neutrino-2** for quick chats and small tasks, or when other apps need the memory. Give it files to search, and check any ID or calculation it gives from memory.
- **Inkling 2 Mini, 2-bit** for harder questions and long logs. Keep it on low effort.

Neutrino-2's [license](https://huggingface.co/FermionResearch/Neutrino-2/blob/main/LICENSE.md) is free for personal use. Larger companies need a commercial license after a 30-day evaluation.

## Limits of this test

- **It's small.** Each round ran once. On low, Inkling alone got six questions right and Neutrino-2 alone got one. That's a hint, not proof.
- **Compression isn't the only difference.** The Inkling build is an uncensored variant, and each model ran on a different engine.
- **Heat and power varied.** Rounds ran one after another on a laptop with no fan, mostly on battery, so compare the quiz times loosely. The speed tests were both on battery.
- **The grading is simple.** A script checks the final `ANSWER:` line against a pattern. The questions and scripts were written with Claude Code, and calculated answers were checked with code where possible.

## Run it yourself

Start one server at a time.

```bash
# Neutrino-2
pip install fermion-research
fermion serve neutrino-2 --port 8037 --effort low --ctx 32k

# or Inkling 2 Mini, 2-bit
brew install incoai/tap/splash
splash serve --model AtomicChat/Inkling-2-Mini-Uncensored-GGUF:AD-IQ2_M \
  --port 8037 --language-only --default-reasoning-effort low
```

Then, from the `scripts` folder:

```bash
python3 q50.py                         # check the question set
python3 run50.py 8037 low results.json # run the 50 questions
```

| Script | What it does |
|---|---|
| `q50.py` | The questions and answer key |
| `run50.py` | Runs the quiz with a 6,000-token limit |
| `runlong.py` | Same quiz, 32,000-token limit, and stops answers that loop |
| `bench.py` | Writing speed and time to first word |
| `longctx.py` | The long-log test |

Every answer and timing is in [`data`](data/). Files marked `PARTIAL` are the rounds I stopped early.
