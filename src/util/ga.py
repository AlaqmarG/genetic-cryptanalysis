"""
Genetic Algorithm module for Vigenere cipher cryptanalysis.

This module implements a genetic algorithm to find the best key for decrypting
Vigenere-encrypted text. It includes chromosome representation, various crossover
operators, mutation, selection, and real-time plotting capabilities.
"""

import random
import string
from util.evaluation import fitness

class Chromosome:
    """
    Represents a candidate solution (key) in the genetic algorithm.

    Attributes:
        length (int): The length of the chromosome (key length).
        genes (str): The string representation of the key, using lowercase letters and '-'.
        fitness (float): The fitness score of this chromosome (lower is better).
    """
    def __init__(self, length, genes=None):
        """
        Initialize a chromosome.

        Args:
            length (int): The length of the chromosome.
            genes (str, optional): Predefined genes; if None, random genes are generated.
        """
        self.length = length
        if genes is None:
            self.genes = ''.join(random.choice(string.ascii_lowercase + '-') for _ in range(length))
        else:
            self.genes = genes
        self.fitness = None

    def evaluate(self, encrypted_text):
        """
        Evaluate the fitness of this chromosome.

        Args:
            encrypted_text (str): The ciphertext to evaluate against.

        Returns:
            float: The fitness score.
        """
        self.fitness = fitness(self.genes, encrypted_text)
        return self.fitness

    def __str__(self):
        return self.genes

    def __repr__(self):
        return f"Chromosome({self.genes})"

def initialize_population(pop_size, chrom_length):
    """
    Initialize a population of chromosomes.

    Args:
        pop_size (int): The number of chromosomes in the population.
        chrom_length (int): The length of each chromosome.

    Returns:
        list[Chromosome]: The initial population.
    """
    return [Chromosome(chrom_length) for _ in range(pop_size)]

def tournament_selection(population, k=2):
    """
    Perform tournament selection to choose a parent.

    Args:
        population (list[Chromosome]): The current population.
        k (int): The tournament size.

    Returns:
        Chromosome: The selected chromosome (best in the tournament).
    """
    selected = random.sample(population, k)
    return min(selected, key=lambda c: c.fitness)

def uniform_crossover(parent1, parent2):
    """
    Perform uniform crossover between two parents.

    Args:
        parent1 (Chromosome): The first parent.
        parent2 (Chromosome): The second parent.

    Returns:
        tuple[Chromosome, Chromosome]: The two offspring.
    """
    genes1 = []
    genes2 = []
    for g1, g2 in zip(parent1.genes, parent2.genes):
        if random.random() < 0.5:
            genes1.append(g1)
            genes2.append(g2)
        else:
            genes1.append(g2)
            genes2.append(g1)
    return Chromosome(parent1.length, ''.join(genes1)), Chromosome(parent1.length, ''.join(genes2))

def pmx_crossover(parent1, parent2):
    """
    Perform Partially Mapped Crossover (PMX) between two parents.

    Args:
        parent1 (Chromosome): The first parent.
        parent2 (Chromosome): The second parent.

    Returns:
        tuple[Chromosome, Chromosome]: The two offspring.
    """
    length = parent1.length
    # Choose two crossover points
    point1 = random.randint(0, length - 2)
    point2 = random.randint(point1 + 1, length - 1)
    
    # Create offspring by copying parents
    child1 = list(parent1.genes)
    child2 = list(parent2.genes)
    
    # Swap the middle segment
    for i in range(point1, point2 + 1):
        child1[i] = parent2.genes[i]
        child2[i] = parent1.genes[i]
    
    # Create mapping for the segment
    mapping1 = {}
    mapping2 = {}
    for i in range(point1, point2 + 1):
        mapping1[parent2.genes[i]] = parent1.genes[i]
        mapping2[parent1.genes[i]] = parent2.genes[i]
    
    # Resolve conflicts outside the segment for child1
    for i in range(length):
        if i < point1 or i > point2:
            val = child1[i]
            if val in mapping1:
                child1[i] = mapping1[val]
    
    # Similarly for child2
    for i in range(length):
        if i < point1 or i > point2:
            val = child2[i]
            if val in mapping2:
                child2[i] = mapping2[val]
    
    return Chromosome(length, ''.join(child1)), Chromosome(length, ''.join(child2))

def one_point_crossover(parent1, parent2):
    """
    Perform one-point crossover between two parents.

    Args:
        parent1 (Chromosome): The first parent.
        parent2 (Chromosome): The second parent.

    Returns:
        tuple[Chromosome, Chromosome]: The two offspring.
    """
    length = parent1.length
    point = random.randint(1, length - 1)
    child1 = Chromosome(length, parent1.genes[:point] + parent2.genes[point:])
    child2 = Chromosome(length, parent2.genes[:point] + parent1.genes[point:])
    return child1, child2

def two_point_crossover(parent1, parent2):
    """
    Perform two-point crossover between two parents.

    Args:
        parent1 (Chromosome): The first parent.
        parent2 (Chromosome): The second parent.

    Returns:
        tuple[Chromosome, Chromosome]: The two offspring.
    """
    length = parent1.length
    point1 = random.randint(0, length - 2)
    point2 = random.randint(point1 + 1, length - 1)
    child1 = Chromosome(length, parent1.genes[:point1] + parent2.genes[point1:point2] + parent1.genes[point2:])
    child2 = Chromosome(length, parent2.genes[:point1] + parent1.genes[point1:point2] + parent2.genes[point2:])
    return child1, child2

def mutate(chromosome, mutation_rate):
    """
    Mutate a chromosome by randomly changing genes.

    Args:
        chromosome (Chromosome): The chromosome to mutate.
        mutation_rate (float): The probability of mutating each gene.

    Returns:
        Chromosome: The mutated chromosome.
    """
    genes = list(chromosome.genes)
    for i in range(len(genes)):
        if random.random() < mutation_rate:
            genes[i] = random.choice(string.ascii_lowercase + '-')
    return Chromosome(chromosome.length, ''.join(genes))

def genetic_algorithm(crossover_rate, mutation_rate, encrypted_text, chrom_length, crossover_type, progress_queue, setting, dataset_name_arg, max_gen=1000, pop_size=200, seed=42, patience=50, epsilon=1e-4, dynamic_stop=True, run_id=None):
    """
    Run the genetic algorithm to find the best key for decryption.

    Args:
        crossover_rate (float): Probability of crossover.
        mutation_rate (float): Probability of mutation per gene.
        encrypted_text (str): The ciphertext.
        chrom_length (int): Length of the chromosome (key).
        crossover_type (str): Type of crossover ('uniform', 'pmx').
        progress_queue: Multiprocessing queue for updates.
        setting (str): Parameter set identifier.
        dataset_name_arg (str): Name of the dataset.
        max_gen (int): Maximum number of generations.
        pop_size (int): Population size.
        seed (int): Random seed.
        patience (int): Number of generations without improvement before stopping.
        epsilon (float): Minimum improvement threshold for early stopping.
        dynamic_stop (bool): Whether to use dynamic early stopping.

    Returns:
        tuple[Chromosome, list[float], list[float]]: Best chromosome, best fitness per gen, avg fitness per gen.
    """
    # Hardcoded parameters
    real_time_plot = True
    progress_update_interval = 5
    
    if seed is not None:
        random.seed(seed)
    
    # Initialize population
    population = initialize_population(pop_size, chrom_length)
    
    # Evaluate initial population
    for chrom in population:
        chrom.evaluate(encrypted_text)
    
    best_fitness_per_gen = []
    avg_fitness_per_gen = []
    
    best_so_far = float('inf')
    patience_counter = 0
    
    # Send an initial progress ping so the plot appears immediately
    if real_time_plot and progress_queue:
        progress_queue.put((setting, crossover_type, dataset_name_arg, [0], [], [], run_id))
    
    for gen in range(max_gen):
        # Record stats
        fitnesses = [c.fitness for c in population if c.fitness is not None]
        best_fit = min(fitnesses)
        avg_fit = sum(fitnesses) / len(fitnesses)
        best_fitness_per_gen.append(best_fit)
        avg_fitness_per_gen.append(avg_fit)
        
        # Early stopping
        if dynamic_stop:
            if best_fit < best_so_far - epsilon:
                best_so_far = best_fit
                patience_counter = 0
            else:
                patience_counter += 1
            if patience_counter >= patience:
                break
        
        if real_time_plot:
            generations = list(range(1, len(best_fitness_per_gen) + 1))
            if progress_queue and gen % progress_update_interval == 0 and gen > 0:
                progress_queue.put((setting, crossover_type, dataset_name_arg, generations, best_fitness_per_gen, avg_fitness_per_gen, run_id))
        
        # Create new population
        new_population = []
        while len(new_population) < pop_size:
            # Selection
            parent1 = tournament_selection(population)
            parent2 = tournament_selection(population)
            
            # Crossover
            if random.random() < crossover_rate:
                if crossover_type == 'uniform':
                    child1, child2 = uniform_crossover(parent1, parent2)
                elif crossover_type == 'pmx':
                    child1, child2 = pmx_crossover(parent1, parent2)
                else:
                    raise ValueError("Invalid crossover type")
            else:
                child1, child2 = parent1, parent2
            
            # Mutation
            child1 = mutate(child1, mutation_rate)
            child2 = mutate(child2, mutation_rate)
            
            # Evaluate
            child1.evaluate(encrypted_text)
            child2.evaluate(encrypted_text)
            
            new_population.extend([child1, child2])
        
        # Elitism: keep the best
        population = sorted(population + new_population, key=lambda c: c.fitness)[:pop_size]
    
    # Final evaluation
    fitnesses = [c.fitness for c in population if c.fitness is not None]
    best_fitness_per_gen.append(min(fitnesses))
    avg_fitness_per_gen.append(sum(fitnesses) / len(fitnesses))
    
    best_chromosome = min(population, key=lambda c: c.fitness if c.fitness is not None else float('inf'))
    
    return best_chromosome, best_fitness_per_gen, avg_fitness_per_gen

def load_data(filename):
    """
    Load encrypted data from a file.

    The file format is: first line is max key length, rest is encrypted text.

    Args:
        filename (str): Path to the data file.

    Returns:
        tuple[int, str]: Max key length and encrypted text.
    """
    with open(filename, 'r') as f:
        lines = f.readlines()
    max_key_len = int(lines[0].strip())
    encrypted_text = ''.join(line.strip() for line in lines[1:])
    return max_key_len, encrypted_text