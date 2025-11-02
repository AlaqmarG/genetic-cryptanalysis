"""
Parameter search script for finding optimal GA parameters.

Tests different crossover and mutation rates to find the best combination
that yields the lowest fitness values for Vigenere cryptanalysis.
"""

import json
import os
import concurrent.futures
from ga import genetic_algorithm, load_data

def evaluate_combo(cr, mr, datasets, crossover_type, num_runs_per_combo):
    """Evaluate one parameter combination across all datasets."""
    dataset_fitnesses = {}
    best_chromosomes = {}
    for dataset_name, (key_len, encrypted) in datasets.items():
        fitnesses = []
        for run in range(num_runs_per_combo):
            seed = 42 + run  # Different seed for each run
            # Run GA
            best_chrom, best_fit, avg_fit = genetic_algorithm(
                cr, mr, encrypted, key_len, crossover_type, None,  # No progress queue
                f"search_{cr}_{mr}_{dataset_name}_run{run}", dataset_name,
                max_gen=500,  # Shorter for search
                pop_size=100,
                seed=seed,
                patience=25,
                epsilon=1e-4,
                dynamic_stop=True
            )
            final_fitness = best_fit[-1] if best_fit else float('inf')
            fitnesses.append(final_fitness)
            if run == num_runs_per_combo - 1:  # Last run
                best_chromosomes[dataset_name] = str(best_chrom)

        avg_fitness_dataset = sum(fitnesses) / len(fitnesses)
        dataset_fitnesses[dataset_name] = avg_fitness_dataset

    overall_avg_fitness = sum(dataset_fitnesses.values()) / len(dataset_fitnesses)

    return {
        'crossover_rate': cr,
        'mutation_rate': mr,
        'overall_avg_fitness': overall_avg_fitness,
        'dataset_fitnesses': dataset_fitnesses,
        'best_chromosomes': best_chromosomes
    }

def run_param_search():
    """
    Run parameter search over different crossover and mutation rates.
    """
    print("Starting parameter search...")

    # Load data
    data1_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'Data1.txt')
    data2_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'Data2.txt')
    data1_key_len, data1_encrypted = load_data(data1_path)
    data2_key_len, data2_encrypted = load_data(data2_path)

    datasets = {
        'Data1': (data1_key_len, data1_encrypted),
        'Data2': (data2_key_len, data2_encrypted)
    }

    crossover_type = 'uniform'  # Focus on uniform crossover for search

    # Parameter ranges
    crossover_rates = [0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 1.0]
    mutation_rates = [0.0, 0.02, 0.05, 0.1, 0.15, 0.2]
    num_runs_per_combo = 5  # Run each combination 5 times for averaging

    results = []

    # Prepare all combos
    combos = [(cr, mr) for cr in crossover_rates for mr in mutation_rates]

    # Run in parallel
    with concurrent.futures.ProcessPoolExecutor(max_workers=8) as executor:  # Use 8 workers
        future_to_combo = {
            executor.submit(evaluate_combo, cr, mr, datasets, crossover_type, num_runs_per_combo): (cr, mr)
            for cr, mr in combos
        }

        for future in concurrent.futures.as_completed(future_to_combo):
            cr, mr = future_to_combo[future]
            try:
                result = future.result()
                results.append(result)
                print(f"Completed: CR={cr}, MR={mr}, Overall Avg Fitness={result['overall_avg_fitness']:.6f}")
            except Exception as exc:
                print(f"Combo {cr}, {mr} generated an exception: {exc}")

    # Sort by overall avg fitness
    results.sort(key=lambda x: x['overall_avg_fitness'])

    # Save results
    results_path = os.path.join(os.path.dirname(__file__), '..', 'results', 'param_search_results.json')
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"Parameter search completed! Results saved to: {results_path}")
    best = results[0]
    print(f"Best combination: CR={best['crossover_rate']}, MR={best['mutation_rate']}, Overall Avg Fitness={best['overall_avg_fitness']:.6f}")
    print(f"Data1 fitness: {best['dataset_fitnesses']['Data1']:.6f}, Data2 fitness: {best['dataset_fitnesses']['Data2']:.6f}")

if __name__ == '__main__':
    run_param_search()