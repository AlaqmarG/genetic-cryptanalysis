"""
Test script for running a single GA experiment with custom parameters.

This script allows you to quickly test different GA configurations on a dataset
without running the full parallel experiment suite.
"""

import os
import json
import datetime
from util.ga import genetic_algorithm, load_data
from util.evaluation import fitness

# ===== CONFIGURATION PARAMETERS =====
# Edit these parameters to test different GA configurations

DATASET_NAME = 'Data2'          # 'Data1' or 'Data2'
CROSSOVER_TYPE = 'pmx'          # 'pmx' or 'uniform'
CROSSOVER_RATE = 0.9            # 0.0 to 1.0
MUTATION_RATE = 0.1             # 0.0 to 1.0
MAX_GENERATIONS = 1000          # Maximum number of generations
POPULATION_SIZE = 200           # Population size
RANDOM_SEED = 42                # Random seed for reproducibility
PATIENCE = 50                   # Early stopping patience
EPSILON = 1e-4                  # Early stopping epsilon
DYNAMIC_STOP = True             # Whether to use dynamic early stopping

# ====================================

def run_single_ga_test(dataset_name=DATASET_NAME, crossover_type=CROSSOVER_TYPE,
                      crossover_rate=CROSSOVER_RATE, mutation_rate=MUTATION_RATE,
                      max_gen=MAX_GENERATIONS, pop_size=POPULATION_SIZE, seed=RANDOM_SEED,
                      patience=PATIENCE, epsilon=EPSILON, dynamic_stop=DYNAMIC_STOP):
    """
    Run a single GA experiment with custom parameters.

    Args:
        dataset_name (str): Name of the dataset ('Data1' or 'Data2').
        crossover_type (str): 'uniform' or 'pmx'.
        crossover_rate (float): Crossover probability.
        mutation_rate (float): Mutation probability.
        max_gen (int): Maximum number of generations.
        pop_size (int): Population size.
        seed (int): Random seed.
        patience (int): Patience for early stopping.
        epsilon (float): Epsilon for early stopping.
        dynamic_stop (bool): Whether to use dynamic early stopping.

    Returns:
        dict: Results of the GA run.
    """
    print("Running GA test with parameters:")
    print(f"  Dataset: {dataset_name}")
    print(f"  Crossover: {crossover_type} (rate: {crossover_rate})")
    print(f"  Mutation rate: {mutation_rate}")
    print(f"  Max generations: {max_gen}")
    print(f"  Population size: {pop_size}")
    print(f"  Seed: {seed}")
    print(f"  Dynamic stopping: {dynamic_stop}")
    print("-" * 50)

    # Load data
    data_path = os.path.join(os.path.dirname(__file__), '..', 'data', f'{dataset_name}.txt')
    key_len, encrypted = load_data(data_path)

    print(f"Loaded {dataset_name}: key length = {key_len}, encrypted text length = {len(encrypted)}")

    # Run GA
    best_chromosome, best_fitness_per_gen, avg_fitness_per_gen = genetic_algorithm(
        crossover_rate=crossover_rate,
        mutation_rate=mutation_rate,
        encrypted_text=encrypted,
        chrom_length=key_len,
        crossover_type=crossover_type,
        progress_queue=None,  # No real-time plotting for single test
        setting='test',
        dataset_name_arg=dataset_name,
        max_gen=max_gen,
        pop_size=pop_size,
        seed=seed,
        patience=patience,
        epsilon=epsilon,
        dynamic_stop=dynamic_stop
    )

    # Calculate final fitness
    final_fitness = fitness(best_chromosome.genes, encrypted)

    print("\nGA completed!")
    print(f"Best chromosome: {best_chromosome}")
    print(f"Final fitness: {final_fitness:.6f}")
    print(f"Generations run: {len(best_fitness_per_gen)}")

    # Save results
    results = {
        'parameters': {
            'dataset': dataset_name,
            'crossover_type': crossover_type,
            'crossover_rate': crossover_rate,
            'mutation_rate': mutation_rate,
            'max_gen': max_gen,
            'pop_size': pop_size,
            'seed': seed,
            'patience': patience,
            'epsilon': epsilon,
            'dynamic_stop': dynamic_stop
        },
        'results': {
            'best_chromosome': str(best_chromosome),
            'final_fitness': final_fitness,
            'generations_completed': len(best_fitness_per_gen),
            'best_fitness_per_gen': best_fitness_per_gen,
            'avg_fitness_per_gen': avg_fitness_per_gen
        }
    }

    # Save to file
    results_dir = os.path.join(os.path.dirname(__file__), '..', 'results', 'Tests')
    os.makedirs(results_dir, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    results_path = os.path.join(results_dir, f'ga_test_{timestamp}.json')

    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)

    print(f"Results saved to: {results_path}")

    return results

def main():
    """
    Run the single GA test with the configured parameters.
    """
    print("GA Single Test Runner")
    print("=" * 50)

    try:
        run_single_ga_test()
    except Exception as e:
        print(f"Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()