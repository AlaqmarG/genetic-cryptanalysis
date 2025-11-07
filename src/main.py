"""
Main entry point for the Genetic Cryptanalysis tool.

This script runs parallel genetic algorithm experiments with different crossover rates,
mutation rates, crossover methods (PMX and Uniform), and datasets (Data1 and Data2).
Results are saved to a JSON file and a summary image.

Settings tested:
a. Crossover rate = 100%, mutation rate = 0%
b. Crossover rate = 100%, mutation rate = 10%
c. Crossover rate = 90%, mutation rate = 0%
d. Crossover rate = 90%, mutation rate = 10%

Runs PMX and Uniform crossovers on both datasets in parallel.
"""

import os
import json
import datetime
import concurrent.futures
import threading
from multiprocessing import Manager
from util.ga import genetic_algorithm, load_data
from util.rt_plot import start_realtime_plot
import random

def plot_results(results, timestamp, experiment_dir):
    """
    Save the results to JSON.
    """
    results_path = os.path.join(experiment_dir, f'experiment_results_{timestamp}.json')
    with open(results_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to: {results_path}")

def run_single_experiment(dataset_name, key_len, encrypted, crossover_type, crossover_rate, mutation_rate, param_name, run, progress_queue):
    """
    Run a single GA experiment with real-time plotting.

    Args:
        dataset_name (str): Name of the dataset.
        key_len (int): Key length.
        encrypted (str): Encrypted text.
        crossover_type (str): 'uniform' or 'pmx'.
        crossover_rate (float): Crossover probability.
        mutation_rate (float): Mutation probability.
        param_name (str): Parameter set name.
        run (int): Run number for this combination.
        progress_queue: Multiprocessing queue for updates.

    Returns:
        dict: Result dictionary with fitness data.
    """
    seed = hash((dataset_name, crossover_type, crossover_rate, mutation_rate, param_name, run, os.urandom(4))) % 2**31
    best, best_fit, avg_fit = genetic_algorithm(
        crossover_rate,
        mutation_rate,
        encrypted,
        key_len,
        crossover_type,
        progress_queue,
        param_name,
        dataset_name,
        max_gen=1000,
        pop_size=200,
        seed=seed,
        patience=50,
        epsilon=1e-4,
        dynamic_stop=True,
        run_id=run
    )
    return {
        'seed': seed,
        'best_chromosome': str(best),
        'best_fitness': best.fitness,
        'best_fitness_per_gen': best_fit,
        'avg_fitness_per_gen': avg_fit
    }

def main():
    """
    Main function to run parallel experiments with real-time plotting.

    Initializes data, runs GA experiments in parallel using ProcessPoolExecutor,
    updates plots in real-time, collects results, and saves to JSON and image.
    """
    print("Starting parallel experiments with real-time plotting...")
    # Load data
    data1_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'Data1.txt')
    data2_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'Data2.txt')
    data1_key_len, data1_encrypted = load_data(data1_path)
    data2_key_len, data2_encrypted = load_data(data2_path)

    datasets = {
        # 'Data1': (data1_key_len, data1_encrypted),
        'Data2': (data2_key_len, data2_encrypted)
    }

    # Parameter settings
    param_sets = [
        {'name': 'a', 'crossover_rate': 1.0, 'mutation_rate': 0.0},
        {'name': 'b', 'crossover_rate': 1.0, 'mutation_rate': 0.1},
        {'name': 'c', 'crossover_rate': 0.9, 'mutation_rate': 0.0},
        {'name': 'd', 'crossover_rate': 0.9, 'mutation_rate': 0.1},
        {'name': 'e', 'crossover_rate': 0.6, 'mutation_rate': 0.1}  # Best parameters from search
    ]

    crossovers = ['uniform', 'pmx']

    num_runs_per_combo = 5  # Number of runs per parameter combination

    total_combos = len(datasets) * len(crossovers) * len(param_sets)

    print("Experiments starting...")

    # Prepare tasks
    tasks = []
    for dataset_name, (key_len, encrypted) in datasets.items():
        for crossover in crossovers:
            for params in param_sets:
                for run in range(num_runs_per_combo):
                    tasks.append((dataset_name, key_len, encrypted, crossover, params['crossover_rate'], params['mutation_rate'], params['name'], run))

    results = {dataset: {crossover: {} for crossover in crossovers} for dataset in datasets}

    def run_pool(progress_queue, experiment_dir, timestamp):
        with concurrent.futures.ProcessPoolExecutor() as executor:
            future_to_task = {}
            for task in tasks:
                dataset_name, key_len, encrypted, crossover, cr, mr, param_name, run = task
                future = executor.submit(
                    run_single_experiment,
                    dataset_name, key_len, encrypted, crossover, cr, mr, param_name, run, progress_queue
                )
                future_to_task[future] = (dataset_name, crossover, param_name)

            for future in concurrent.futures.as_completed(future_to_task):
                dataset_name, crossover, param_name = future_to_task[future]
                try:
                    result = future.result()
                    if param_name not in results[dataset_name][crossover]:
                        results[dataset_name][crossover][param_name] = []
                    results[dataset_name][crossover][param_name].append(result)
                    # Removed individual completion print
                except Exception as exc:
                    print(f"Task {dataset_name} {crossover} {param_name} generated an exception: {exc}")

        # After all tasks are done, save results
        plot_results(results, timestamp, experiment_dir)
        print("All experiments completed!")

    # Get results dir
    results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    experiment_dir = os.path.join(results_dir, 'Discovery', f'experiment_{timestamp}')
    os.makedirs(experiment_dir, exist_ok=True)

    # Manager queue for inter-process updates
    with Manager() as manager:
        progress_queue = manager.Queue()

        # Start pool in background thread
        pool_thread = threading.Thread(target=run_pool, args=(progress_queue, experiment_dir, timestamp), daemon=True)
        pool_thread.start()

        # Run the realtime plotter on the main thread (blocks until window closed)
        start_realtime_plot(progress_queue, experiment_dir, timestamp, total_combos)

        # Ensure pool thread finished
        pool_thread.join()

if __name__ == '__main__':
    main()