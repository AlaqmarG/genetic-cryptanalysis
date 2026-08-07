```
   5'- A==T - G≡≡C - T==A - C≡≡G - A==T - G≡≡C - T==A - C≡≡G -3'
        |      |      |      |      |      |      |      |
   3'- T==A - C≡≡G - A==T - G≡≡C - T==A - C≡≡G - A==T - G≡≡C -5'

              G E N E T I C   C R Y P T A N A L Y S I S
       evolving a population of keys until one of them breaks the cipher
```

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.7+-39ff14?labelColor=1a1a2e)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-00b09b?labelColor=1a1a2e)](LICENSE)
[![Algorithm](https://img.shields.io/badge/Algorithm-Genetic-ff6ec7?labelColor=1a1a2e)](#the-loop)

</div>

---

## Lab notebook, entry 1

No key. No dictionary. No known plaintext. Just a **Vigenère cipher** and a population of random strings that get scored on one thing: how English the text looks once you decrypt with them. Letter frequencies close to natural English (`e` and `t` common, `q` and `z` rare) score well; noise doesn't. Score well and you survive to breed. Generation over generation, gibberish gives way to structure, and a legible key climbs out of the noise.

```
random key  →  decrypt  →  score against English letter frequencies  →  select · breed · mutate  →  repeat
```

## The loop

Every run is the same cycle, spun until fitness stops improving:

```mermaid
flowchart TD
    A(["Gen 0: Initialize<br/>random population"]) --> B["Evaluate Fitness<br/>(English letter-frequency match)"]
    B --> C["Select<br/>(tournament)"]
    C --> D{"Crossover"}
    D -->|Uniform| E["Recombine genes"]
    D -->|PMX| E
    E --> F["Mutate<br/>(random gene flips)"]
    F --> B
    B -.->|fitness stalls<br/>for N generations| G(["Converged Key"])

    style A fill:#1a1a2e,stroke:#39ff14,color:#39ff14
    style G fill:#1a1a2e,stroke:#ff6ec7,color:#ff6ec7
```

Tournament selection picks parents, crossover recombines their genes, mutation nudges a few letters at random, and elitism keeps the strongest chromosomes from vanishing between generations. Runs stop early once the best fitness stalls for a set number of generations (patience), rather than grinding to a fixed limit.

## Field notes: two runs, generation by generation

Real series pulled from `results/Discovery/experiment_20251107_025154/experiment_results_20251107_025154.json` — lower fitness is better.

**Run A — `Data1`, 26-letter key, uniform crossover**

| Generation | Best fitness | What the population looks like |
|---|---|---|
| Gen 0 | 0.6191 | Random letters, no structure |
| Gen 10 | 0.3736 | Frequency profile starting to drift toward English |
| Gen 20 | 0.1959 | Recognizable fragments forming |
| Gen 30 | 0.1270 | Most of the key locked in |
| Gen 60 | 0.0815 | Converged — plateaus for the rest of the run |

Converged key: `thgsisasupersecurepassjord` — decrypts the ciphertext to something one substitution away from *"this is a super secure password"*. Two genes (`g`→`i`, `j`→`w`) never got corrected because they cost the fitness function almost nothing to leave wrong.

**Run B — `Data2`, 40-letter key (with `-` wildcard genes), PMX crossover**

| Generation | Best fitness | What the population looks like |
|---|---|---|
| Gen 0 | 0.6582 | Random letters, no structure |
| Gen 100 | 0.3363 | First coherent substrings appear |
| Gen 300 | 0.1904 | Long correct runs, still noisy edges |
| Gen 500 | 0.1342 | Mostly stable |
| Gen 700 | 0.1137 | Converged |

Converged key: `sup--ercalifka-g-ilis-ticqopiplidocious-` — the `-` genes are wildcard positions the algorithm learned to leave inert, and the rest spells out `supercalifragilisticexpialidocious` with a handful of residual mismatches. A longer, harder key takes PMX roughly 7x the generations that uniform crossover needed on the shorter one above — see [Two ways to recombine a key](#two-ways-to-recombine-a-key) for why.

## Specimens

<div align="center">

<img src="results/Discovery/experiment_20251107_025154/discovery_graph.png" width="90%" alt="Realtime GA fitness evolution across parameter sets"/>

<sub>**Specimen 1** — `experiment_20251107_025154`. Five parameter sets (crossover/mutation rate combinations `a`–`e`) × two crossover operators × two datasets, five seeded runs each, tracked live as every population converges in parallel.</sub>

<br/><br/>

<img src="results/Tests/single_20251107_145840/single_run_20251107_145840.png" width="65%" alt="Single GA run fitness curve, best and average"/>

<sub>**Specimen 2** — `single_20251107_145840`. One isolated run, best (solid) vs. average (dashed) population fitness dropping as the key sharpens generation by generation.</sub>

</div>

## Two ways to recombine a key

- **Uniform crossover** — for every letter position, independently decide which parent contributes it. Aggressive mixing, no structural bias. Fast to converge on short keys (Run A above: ~60 generations).
- **PMX (Partially Mapped Crossover)** — swaps a contiguous segment between parents and repairs the rest through a mapping so relative positioning survives the swap. Order-preserving, borrowed from permutation problems. Slower to settle but held together better on the longer 40-letter key (Run B above: ~700 generations).

Both are pitted against each other across every experiment, alongside a sweep of crossover and mutation rates (`a` through `e`), so `discovery_graph.png` doubles as a small study in which evolutionary pressure finds the key fastest.

## Under the hood

| Piece | Role |
|---|---|
| `src/util/evaluation.py` | Vigenère encrypt/decrypt + the English-frequency fitness function |
| `src/util/ga.py` | Chromosomes, tournament selection, crossover operators, mutation, the evolution loop |
| `src/util/rt_plot.py` | Realtime matplotlib dashboard fed by a multiprocessing queue |
| `src/main.py` | Parallel sweep across parameter sets, crossovers, and datasets |
| `src/test.py` | Single tunable run for quickly poking at one configuration |

```
python src/main.py     # full parallel sweep, writes results/Discovery/
python src/test.py     # one configurable run, writes results/Tests/
```

No setup beyond `pip install matplotlib numpy`. Everything runs from the project root.

---

<div align="center">
<sub>Built by Alaqmar Gandhi for Brock University (COSC 3P71)</sub>
</div>
