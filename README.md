# Genetic Cryptanalysis

A Python genetic algorithm that tries to recover Vigenere cipher keys. It scores each candidate key by how closely the decrypted text matches English letter frequencies. It was written as coursework.

## Running it

Requires Python 3 with matplotlib and numpy (the author used Python 3.14; other versions were not tested). Run from the project root:

```bash
pip install matplotlib numpy
python src/main.py   # full experiment grid
python src/test.py   # one run, settings at the top of the file
```

These commands were not re-run when this README was written.

- `src/main.py` runs a grid of 5 crossover/mutation settings, 2 crossover types (uniform, PMX) and 2 datasets, 5 runs each (100 runs), in parallel with a live matplotlib plot. Output goes to `results/Discovery/experiment_<timestamp>/`.
- `src/test.py` runs one GA with the settings in its CONFIG block, shows a live plot, and saves to `results/Tests/single_<timestamp>/`.

## How it works

- Chromosome: a key of up to N letters, where N is the first line of the data file (26 for `data/Data1.txt`, 40 for `data/Data2.txt`).
- Fitness (`src/util/evaluation.py`): sum of absolute differences between the decrypted text's letter frequencies and English frequencies. Lower is better.
- GA (`src/util/ga.py`): population 200, tournament selection (k=2), uniform or PMX crossover, per-gene mutation, elitism, stop early after 50 generations without improvement.

Parameter sets used in `main.py`:

| Set | Crossover rate | Mutation rate |
|-----|----------------|---------------|
| a | 1.0 | 0.0 |
| b | 1.0 | 0.1 |
| c | 0.9 | 0.0 |
| d | 0.9 | 0.1 |
| e | 0.6 | 0.1 |

## Results

From the committed run in `results/Discovery/experiment_20251107_025154/`:

- Data1, uniform crossover: set d reached best fitness 0.0815 in all 5 runs; set b reached 0.0815 in 4 of 5 runs and 0.0836 in the other. The best keys (for example `thgsisasupersecurepassjord`) are close to `thisisasupersecurepassword`.
- Data2: most runs stall around 0.45 to 0.5. The best runs are PMX at about 0.095 to 0.147.
- No parameter set is clearly best in this run.

## Limits

- Data2 is mostly not solved.
- PMX is designed for permutations, and Vigenere keys can repeat letters, so it can produce odd offspring here.
- No tests.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Security reports: [SECURITY.md](SECURITY.md).

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).

Alaqmar Gandhi
