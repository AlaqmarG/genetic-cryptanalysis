# Genetic Cryptanalysis Project

This project implements a Genetic Algorithm for cryptanalysis of the Vigenere cipher.

## Project Structure

- `references/`: Assignment-provided files (PDF, Java code, etc.) - ignored by git.
- `data/`: Dataset files (Data1.txt, Data2.txt).
- `src/`: Source code.
  - `evaluation.py`: Fitness evaluation functions.
  - `ga.py`: Genetic algorithm implementation.
  - `main.py`: Entry point for running experiments.
  - `run_experiments.py`: Full experiment suite.
  - `optimize_params.py`: Parameter optimization.
  - `quick_plot.py`: Real-time plotting demo.
  - `visualize.py`: Result visualization.
- `results/`: Saved experiment results (JSON files with timestamps).

## Usage

Run from the root directory.

### Run Experiments
```bash
python src/main.py experiments
```

### Optimize Parameters
```bash
python src/main.py optimize
```

### Quick Plot Demo
```bash
python src/main.py plot
```

### View Results
```bash
python src/main.py view
```
This allows interactive browsing of saved results, with tables and plots.

## Requirements
- Python 3
- matplotlib
- tqdm
- numpy