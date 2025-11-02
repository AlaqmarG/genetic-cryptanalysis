# Genetic Cryptanalysis Project

## Overview

This project uses a Genetic Algorithm to break Vigenere cipher encryption. It evolves populations of candidate keys to find those that produce decrypted text closest to English language patterns, measured by letter frequency analysis.

## Getting Started

### Requirements
- Python 3.7+
- matplotlib
- numpy

Install dependencies:
```bash
pip install matplotlib numpy
```

### Runnable Files

All commands run from the project root directory.

#### `src/main.py`
**Command:** `python src/main.py`  
**Description:** Runs parallel GA experiments with realtime plotting. Tests 5 parameter sets across uniform/PMX crossover and both datasets. Opens matplotlib window with live fitness curves and progress tables. Saves results to timestamped folder in `results/`.  
**Runtime:** ~10-30 minutes depending on hardware.

#### `src/param_search.py`
**Command:** `python src/param_search.py`  
**Description:** Optimizes GA parameters by testing 48 combinations of crossover/mutation rates. Runs multiple trials per combination and saves ranked results to `results/param_search_results.json`.  
**Runtime:** ~30-60 minutes (parallel execution).

## Project Structure

- `data/`: Encrypted ciphertext datasets
  - `Data1.txt`: Vigenere-encrypted text with 26-character key
  - `Data2.txt`: Vigenere-encrypted text with 40-character key
- `src/`: Source code
  - `evaluation.py`: Fitness evaluation functions (decrypt, encrypt, fitness based on letter frequencies)
  - `ga.py`: Genetic algorithm implementation (chromosomes, selection, crossover, mutation)
  - `main.py`: Main script for parallel experiment execution with realtime plotting
  - `param_search.py`: Parameter optimization script
  - `rt_plot.py`: Realtime plotting module with matplotlib tables and progress tracking
- `results/`: Output directory for experiment results
  - JSON files with detailed fitness data and best chromosomes
  - PNG images of final plots
  - `param_search_results.json`: Parameter search outcomes
- `references/`: Assignment materials (ignored by git)
- `.gitignore`: Excludes cache files, venv, and references

## Usage

### Running Experiments
Execute the main experiment suite:
```bash
python src/main.py
```
This will:
- Load both datasets
- Run GA with 5 parameter sets (a-e) including optimal settings from parameter search
- Test uniform and PMX crossover on each dataset
- Display realtime plots with fitness evolution curves and progress tables
- Save results to `results/experiment_[timestamp]/` with JSON and PNG files

### Parameter Optimization
Find optimal GA parameters:
```bash
python src/param_search.py
```
This will:
- Test 48 parameter combinations (8 crossover rates × 6 mutation rates)
- Run 5 trials per combination on both datasets
- Average fitness scores and rank combinations
- Output results to `results/param_search_results.json`

## Results Interpretation

- **Fitness Score**: Lower values indicate better key candidates (closer to English frequency distribution)
- **Parameter Sets**:
  - a: CR=1.0, MR=0.0
  - b: CR=1.0, MR=0.1
  - c: CR=0.9, MR=0.0
  - d: CR=0.9, MR=0.1
  - e: CR=0.6, MR=0.1 (optimal from search)
- **Crossover Types**: Uniform (random gene swapping) vs PMX (preserves relative ordering)
- **Datasets**: Data1 (shorter key) vs Data2 (longer key)

Experiment results include best chromosomes (decrypted keys), fitness evolution over generations, and comparative performance across configurations.