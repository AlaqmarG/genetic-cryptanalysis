<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f0c29,50:1a1a40,100:00b09b&height=220&section=header&text=Genetic%20Cryptanalysis&fontSize=48&fontColor=39ff14&fontAlignY=35&desc=Evolving%20keys%20to%20break%20the%20Vigenere%20cipher&descAlignY=55&descSize=18&animation=fadeIn" width="100%"/>

[![Python](https://img.shields.io/badge/Python-3.7+-39ff14?style=for-the-badge&logo=python&logoColor=white&labelColor=0f0c29)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-00b09b?style=for-the-badge&labelColor=0f0c29)](LICENSE)
[![GitHub](https://img.shields.io/badge/GitHub-Repo-black?style=for-the-badge&logo=github&labelColor=0f0c29)](https://github.com/AlaqmarG/genetic-cryptanalysis)

*No key. No dictionary. Just a population of random strings learning to sound like English.*

</div>

---

## What's happening here

A **Vigenere cipher** shifts each letter of a message by a key that repeats over and over. Crack the key and the whole message falls open — but the key space is enormous, and there's no gradient to climb toward it directly.

So this project doesn't search for the key. It **evolves** one.

A population of candidate keys — random strings of letters — gets scored purely by *how English the text looks once decrypted with them*. No dictionary, no known plaintext, no cheating: just how closely the resulting letter frequencies match the natural distribution of English (`e` and `t` common, `q` and `z` rare). Keys that decrypt into something more English-shaped survive and breed; the rest get discarded. Generation over generation, gibberish gives way to structure, and a legible key emerges from noise.

```
random-key  →  decrypt  →  score against English letter frequencies  →  select, breed, mutate  →  repeat
```

## Watching it think

Run an experiment and a live dashboard opens: fitness curves dropping generation by generation as the population converges, side-by-side comparisons across crossover strategies and datasets, and a table ticking over with the current best and average fitness in real time. It's less "run a script" and more "watch a population learn."

<div align="center">
<img src="results/Discovery/experiment_20251107_025154/discovery_graph.png" width="90%" alt="Realtime GA fitness evolution across parameter sets"/>
<br/><sub>Five parameter sets × two crossover operators × two datasets, tracked live as populations converge.</sub>
</div>

<div align="center">
<img src="results/Tests/single_20251107_145840/single_run_20251107_145840.png" width="60%" alt="Single GA run fitness curve"/>
<br/><sub>A single run — best (solid) and average (dashed) fitness dropping as the key sharpens.</sub>
</div>

Each generation: tournament selection picks parents, crossover recombines their genes, mutation nudges a few letters at random, and elitism keeps the strongest chromosomes from vanishing. Runs stop early once fitness stalls for a set number of generations, rather than grinding to a fixed limit.

## Two ways to recombine a key

- **Uniform crossover** — for every letter position, independently decide which parent contributes it. Aggressive mixing, no structural bias.
- **PMX (Partially Mapped Crossover)** — swaps a contiguous segment between parents and repairs the rest through a mapping so relative positioning survives the swap. Classic order-preserving crossover borrowed from permutation problems.

Both are pitted against each other across every experiment, alongside a sweep of crossover and mutation rates, so the plots double as a small study in *which evolutionary pressure actually finds the key fastest*.

## Under the hood

| Piece | Role |
|---|---|
| `src/util/evaluation.py` | Vigenere encrypt/decrypt + the English-frequency fitness function |
| `src/util/ga.py` | Chromosomes, selection, crossover operators, mutation, the evolution loop |
| `src/util/rt_plot.py` | Realtime matplotlib dashboard fed by a multiprocessing queue |
| `src/main.py` | Parallel sweep across parameter sets, crossovers, and datasets |
| `src/test.py` | Single tunable run for quickly poking at one configuration |

Everything runs from the project root (`python src/main.py` for the full parallel sweep, `python src/test.py` for one configurable run) — no other setup beyond `pip install matplotlib numpy`.

---

<div align="center">

*Built by Alaqmar Gandhi for Brock University (COSC 3P71)*

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:00b09b,50:1a1a40,100:0f0c29&height=100&section=footer" width="100%"/>

</div>
