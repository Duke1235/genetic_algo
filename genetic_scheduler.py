"""
CS 461 AI - Program 2: Genetic Algorithm for Activity Scheduling
Author: Alex G
Date: December 2, 2025

This program uses a genetic algorithm to optimize activity scheduling
for the Seminar Learning Association (SLA).
"""

import random
import numpy as np
from copy import deepcopy
from typing import List, Dict, Tuple
import plotext as plt
from datetime import datetime

# ============================================================================
# DATA STRUCTURES AND CONSTANTS
# ============================================================================

# Facilitators
FACILITATORS = ["Lock", "Glen", "Banks", "Richards", "Shaw", 
                "Singer", "Uther", "Tyler", "Numen", "Zeldin"]

# Time slots (as strings for easy display)
TIMES = ["10 AM", "11 AM", "12 PM", "1 PM", "2 PM", "3 PM"]

# Room definitions with capacities
ROOMS = {
    "Beach 201": 18,
    "Beach 301": 25,
    "Frank 119": 95,
    "Loft 206": 55,
    "Loft 310": 48,
    "James 325": 110,
    "Roman 201": 40,
    "Roman 216": 80,
    "Slater 003": 32
}

# Activity definitions
ACTIVITIES = {
    "SLA101A": {
        "enrollment": 40,
        "preferred": ["Glen", "Lock", "Banks"],
        "other": ["Numen", "Richards", "Shaw", "Singer"]
    },
    "SLA101B": {
        "enrollment": 35,
        "preferred": ["Glen", "Lock", "Banks"],
        "other": ["Numen", "Richards", "Shaw", "Singer"]
    },
    "SLA191A": {
        "enrollment": 45,
        "preferred": ["Glen", "Lock", "Banks"],
        "other": ["Numen", "Richards", "Shaw", "Singer"]
    },
    "SLA191B": {
        "enrollment": 40,
        "preferred": ["Glen", "Lock", "Banks"],
        "other": ["Numen", "Richards", "Shaw", "Singer"]
    },
    "SLA201": {
        "enrollment": 60,
        "preferred": ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
        "other": ["Richards", "Uther", "Shaw"]
    },
    "SLA291": {
        "enrollment": 50,
        "preferred": ["Glen", "Banks", "Zeldin", "Lock", "Singer"],
        "other": ["Richards", "Uther", "Shaw"]
    },
    "SLA303": {
        "enrollment": 25,
        "preferred": ["Glen", "Zeldin"],
        "other": ["Banks"]
    },
    "SLA304": {
        "enrollment": 20,
        "preferred": ["Singer", "Uther"],
        "other": ["Richards"]
    },
    "SLA394": {
        "enrollment": 15,
        "preferred": ["Tyler", "Singer"],
        "other": ["Richards", "Zeldin"]
    },
    "SLA449": {
        "enrollment": 30,
        "preferred": ["Tyler", "Zeldin", "Uther"],
        "other": ["Zeldin", "Shaw"]
    },
    "SLA451": {
        "enrollment": 90,
        "preferred": ["Lock", "Banks", "Zeldin"],
        "other": ["Tyler", "Singer", "Shaw", "Glen"]
    }
}

ACTIVITY_NAMES = list(ACTIVITIES.keys())

# ============================================================================
# SCHEDULE CLASS
# ============================================================================

class Schedule:
    """Represents a complete activity schedule."""
    
    def __init__(self, random_init=True):
        """
        Initialize a schedule.
        Each activity gets assigned a room, time, and facilitator.
        """
        self.assignments = {}
        self.fitness = None
        
        if random_init:
            for activity in ACTIVITY_NAMES:
                self.assignments[activity] = {
                    "room": random.choice(list(ROOMS.keys())),
                    "time": random.choice(TIMES),
                    "facilitator": random.choice(FACILITATORS)
                }
    
    def copy(self):
        """Create a deep copy of this schedule."""
        new_schedule = Schedule(random_init=False)
        new_schedule.assignments = deepcopy(self.assignments)
        new_schedule.fitness = self.fitness
        return new_schedule
    
    def get_time_index(self, time: str) -> int:
        """Convert time string to index (for consecutive time calculation)."""
        return TIMES.index(time)
    
    def calculate_fitness(self) -> float:
        """
        Calculate the fitness score for this schedule based on all constraints.
        Higher fitness = better schedule.
        """
        fitness = 0.0
        
        # Track room/time conflicts and facilitator loads
        time_room_map = {}  # (time, room) -> [activities]
        time_facilitator_map = {}  # (time, facilitator) -> [activities]
        facilitator_total = {}  # facilitator -> total activities
        facilitator_times = {}  # facilitator -> [times]
        
        for activity, assignment in self.assignments.items():
            room = assignment["room"]
            time = assignment["time"]
            facilitator = assignment["facilitator"]
            
            # Build maps
            key = (time, room)
            if key not in time_room_map:
                time_room_map[key] = []
            time_room_map[key].append(activity)
            
            key2 = (time, facilitator)
            if key2 not in time_facilitator_map:
                time_facilitator_map[key2] = []
            time_facilitator_map[key2].append(activity)
            
            if facilitator not in facilitator_total:
                facilitator_total[facilitator] = 0
                facilitator_times[facilitator] = []
            facilitator_total[facilitator] += 1
            if time not in facilitator_times[facilitator]:
                facilitator_times[facilitator].append(time)
        
        # Now calculate fitness for each activity
        for activity, assignment in self.assignments.items():
            room = assignment["room"]
            time = assignment["time"]
            facilitator = assignment["facilitator"]
            enrollment = ACTIVITIES[activity]["enrollment"]
            room_capacity = ROOMS[room]
            
            # 1. Room/Time conflict: -0.5 for each conflict
            key = (time, room)
            if len(time_room_map[key]) > 1:
                fitness -= 0.5
            
            # 2. Room size constraints
            if room_capacity < enrollment:
                # Too small
                fitness -= 0.5
            elif room_capacity > 3 * enrollment:
                # Way too big
                fitness -= 0.4
            elif room_capacity > 1.5 * enrollment:
                # Too big
                fitness -= 0.2
            else:
                # Good fit
                fitness += 0.3
            
            # 3. Facilitator preference
            if facilitator in ACTIVITIES[activity]["preferred"]:
                fitness += 0.5
            elif facilitator in ACTIVITIES[activity]["other"]:
                fitness += 0.2
            else:
                fitness -= 0.1
            
            # 4. Facilitator load for this time slot
            key2 = (time, facilitator)
            if len(time_facilitator_map[key2]) == 1:
                fitness += 0.2
            else:
                fitness -= 0.2
        
        # 5. Facilitator total load
        for facilitator, total in facilitator_total.items():
            if total > 4:
                fitness -= 0.5
            elif total < 3:
                # Exception for Dr. Tyler
                if facilitator == "Tyler":
                    if total < 2:
                        fitness -= 0.4
                else:
                    fitness -= 0.4
        
        # 6. Facilitator consecutive time slots
        for facilitator, times in facilitator_times.items():
            time_indices = sorted([self.get_time_index(t) for t in times])
            for i in range(len(time_indices) - 1):
                if time_indices[i+1] - time_indices[i] == 1:
                    # Consecutive time slots - apply same rules as SLA 191/101
                    # This is handled below in activity-specific section
                    pass
        
        # 7. Activity-specific adjustments
        
        # SLA 101 sections
        if "SLA101A" in self.assignments and "SLA101B" in self.assignments:
            time_a = self.get_time_index(self.assignments["SLA101A"]["time"])
            time_b = self.get_time_index(self.assignments["SLA101B"]["time"])
            time_diff = abs(time_a - time_b)
            
            if time_diff > 4:
                fitness += 0.5
            elif time_diff == 0:
                fitness -= 0.5
        
        # SLA 191 sections
        if "SLA191A" in self.assignments and "SLA191B" in self.assignments:
            time_a = self.get_time_index(self.assignments["SLA191A"]["time"])
            time_b = self.get_time_index(self.assignments["SLA191B"]["time"])
            time_diff = abs(time_a - time_b)
            
            if time_diff > 4:
                fitness += 0.5
            elif time_diff == 0:
                fitness -= 0.5
        
        # SLA 191 and SLA 101 interactions
        sla_191_sections = ["SLA191A", "SLA191B"]
        sla_101_sections = ["SLA101A", "SLA101B"]
        
        for s191 in sla_191_sections:
            for s101 in sla_101_sections:
                if s191 in self.assignments and s101 in self.assignments:
                    time_191 = self.get_time_index(self.assignments[s191]["time"])
                    time_101 = self.get_time_index(self.assignments[s101]["time"])
                    time_diff = abs(time_191 - time_101)
                    
                    room_191 = self.assignments[s191]["room"]
                    room_101 = self.assignments[s101]["room"]
                    
                    is_191_roman_beach = "Roman" in room_191 or "Beach" in room_191
                    is_101_roman_beach = "Roman" in room_101 or "Beach" in room_101
                    
                    if time_diff == 1:
                        # Consecutive time slots
                        fitness += 0.5
                        # Check building constraint
                        if (is_191_roman_beach and not is_101_roman_beach) or \
                           (not is_191_roman_beach and is_101_roman_beach):
                            fitness -= 0.4
                    elif time_diff == 2:
                        # Separated by 1 hour
                        fitness += 0.25
                    elif time_diff == 0:
                        # Same time slot
                        fitness -= 0.25
        
        self.fitness = fitness
        return fitness
    
    def mutate(self, mutation_rate: float):
        """
        Mutate this schedule with given probability.
        Each activity has mutation_rate chance to have one of its
        assignments (room, time, or facilitator) randomly changed.
        """
        for activity in ACTIVITY_NAMES:
            if random.random() < mutation_rate:
                # Randomly choose what to mutate
                choice = random.choice(["room", "time", "facilitator"])
                
                if choice == "room":
                    self.assignments[activity]["room"] = random.choice(list(ROOMS.keys()))
                elif choice == "time":
                    self.assignments[activity]["time"] = random.choice(TIMES)
                else:  # facilitator
                    self.assignments[activity]["facilitator"] = random.choice(FACILITATORS)
        
        # Reset fitness since schedule changed
        self.fitness = None
    
    def __str__(self) -> str:
        """String representation of the schedule."""
        result = []
        result.append("=" * 80)
        result.append("SCHEDULE")
        result.append("=" * 80)
        
        # Group by time
        for time in TIMES:
            result.append(f"\n{time}:")
            result.append("-" * 80)
            
            for activity in ACTIVITY_NAMES:
                if self.assignments[activity]["time"] == time:
                    room = self.assignments[activity]["room"]
                    facilitator = self.assignments[activity]["facilitator"]
                    enrollment = ACTIVITIES[activity]["enrollment"]
                    capacity = ROOMS[room]
                    
                    result.append(f"  {activity:12} | Room: {room:15} (Cap: {capacity:3}, Enr: {enrollment:2}) | Fac: {facilitator}")
        
        if self.fitness is not None:
            result.append("\n" + "=" * 80)
            result.append(f"FITNESS SCORE: {self.fitness:.3f}")
            result.append("=" * 80)
        
        return "\n".join(result)


# ============================================================================
# GENETIC ALGORITHM FUNCTIONS
# ============================================================================

def softmax_selection(population: List[Schedule]) -> Schedule:
    """
    Select a schedule from the population using softmax probability.
    Higher fitness = higher probability of selection.
    """
    # Get fitness scores
    fitness_scores = np.array([s.fitness for s in population])
    
    # Shift scores to avoid numerical issues (subtract min)
    fitness_scores = fitness_scores - np.min(fitness_scores) + 1.0
    
    # Apply softmax
    exp_scores = np.exp(fitness_scores - np.max(fitness_scores))  # Numerical stability
    probabilities = exp_scores / np.sum(exp_scores)
    
    # Select based on probabilities
    idx = np.random.choice(len(population), p=probabilities)
    return population[idx]


def crossover(parent1: Schedule, parent2: Schedule) -> Schedule:
    """
    Create offspring by combining two parent schedules.
    Uses uniform crossover: each activity randomly inherits from one parent.
    """
    child = Schedule(random_init=False)
    
    for activity in ACTIVITY_NAMES:
        # Randomly choose which parent to inherit from
        if random.random() < 0.5:
            child.assignments[activity] = deepcopy(parent1.assignments[activity])
        else:
            child.assignments[activity] = deepcopy(parent2.assignments[activity])
    
    return child


def evolve_population(population: List[Schedule], 
                      mutation_rate: float) -> List[Schedule]:
    """
    Evolve the population by creating offspring through selection and crossover,
    then applying mutation.
    """
    new_population = []
    
    # Create offspring (same size as population)
    for _ in range(len(population)):
        # Select two parents
        parent1 = softmax_selection(population)
        parent2 = softmax_selection(population)
        
        # Create offspring through crossover
        child = crossover(parent1, parent2)
        
        # Mutate
        child.mutate(mutation_rate)
        
        new_population.append(child)
    
    return new_population


# ============================================================================
# MAIN GENETIC ALGORITHM
# ============================================================================

def run_genetic_algorithm(population_size=500, 
                          initial_mutation_rate=0.01,
                          min_generations=100,
                          improvement_threshold=0.01):
    """
    Run the genetic algorithm to find an optimal schedule.
    
    Args:
        population_size: Number of schedules in population (>= 250)
        initial_mutation_rate: Starting mutation rate
        min_generations: Minimum number of generations to run
        improvement_threshold: Stop when improvement < this value
    """
    print("=" * 80)
    print("GENETIC ALGORITHM SCHEDULER")
    print("=" * 80)
    print(f"Population Size: {population_size}")
    print(f"Initial Mutation Rate: {initial_mutation_rate}")
    print(f"Minimum Generations: {min_generations}")
    print(f"Improvement Threshold: {improvement_threshold * 100}%")
    print("=" * 80)
    
    # Initialize population
    print("\nInitializing random population...")
    population = [Schedule() for _ in range(population_size)]
    
    # Calculate initial fitness
    print("Calculating initial fitness...")
    for schedule in population:
        schedule.calculate_fitness()
    
    # Track statistics
    generation = 0
    mutation_rate = initial_mutation_rate
    
    best_fitness_history = []
    avg_fitness_history = []
    worst_fitness_history = []
    
    best_overall_schedule = None
    best_overall_fitness = float('-inf')
    
    print("\nStarting evolution...\n")
    
    while True:
        generation += 1
        
        # Calculate statistics
        fitness_scores = [s.fitness for s in population]
        best_fitness = max(fitness_scores)
        avg_fitness = np.mean(fitness_scores)
        worst_fitness = min(fitness_scores)
        
        best_fitness_history.append(best_fitness)
        avg_fitness_history.append(avg_fitness)
        worst_fitness_history.append(worst_fitness)
        
        # Track best overall
        if best_fitness > best_overall_fitness:
            best_overall_fitness = best_fitness
            best_idx = fitness_scores.index(best_fitness)
            best_overall_schedule = population[best_idx].copy()
        
        # Calculate improvement
        if generation > 1:
            improvement = (avg_fitness - avg_fitness_history[-2]) / abs(avg_fitness_history[-2]) if avg_fitness_history[-2] != 0 else 0
        else:
            improvement = float('inf')
        
        # Print progress
        if generation % 10 == 0 or generation <= 5:
            print(f"Gen {generation:4} | Best: {best_fitness:7.3f} | Avg: {avg_fitness:7.3f} | "
                  f"Worst: {worst_fitness:7.3f} | Improvement: {improvement*100:6.2f}% | "
                  f"Mutation Rate: {mutation_rate:.4f}")
        
        # Check termination conditions
        if generation >= min_generations:
            if abs(improvement) < improvement_threshold:
                print(f"\nTerminating: Improvement ({improvement*100:.2f}%) below threshold ({improvement_threshold*100}%)")
                break
        
        # Evolve population
        population = evolve_population(population, mutation_rate)
        
        # Calculate fitness for new population
        for schedule in population:
            schedule.calculate_fitness()
        
        # Optional: Adjust mutation rate (halve every 50 generations after 100)
        if generation > 100 and generation % 50 == 0 and mutation_rate > 0.0001:
            mutation_rate = mutation_rate / 2
            print(f"\n>>> Mutation rate adjusted to {mutation_rate:.6f}\n")
    
    print("\n" + "=" * 80)
    print("EVOLUTION COMPLETE")
    print("=" * 80)
    print(f"Total Generations: {generation}")
    print(f"Final Best Fitness: {best_overall_fitness:.3f}")
    print(f"Final Average Fitness: {avg_fitness:.3f}")
    print(f"Final Mutation Rate: {mutation_rate:.6f}")
    print("=" * 80)
    
    # Plot fitness over generations
    print("\nGenerating fitness plot...")
    plot_fitness(best_fitness_history, avg_fitness_history, worst_fitness_history)
    
    # Save results
    save_results(best_overall_schedule, generation, 
                 best_fitness_history, avg_fitness_history, worst_fitness_history)
    
    return best_overall_schedule, best_fitness_history, avg_fitness_history


def plot_fitness(best_history, avg_history, worst_history):
    """Plot fitness over generations using plotext."""
    plt.clear_figure()
    plt.plot(best_history, label="Best")
    plt.plot(avg_history, label="Average")
    plt.plot(worst_history, label="Worst")
    plt.title("Fitness Over Generations")
    plt.xlabel("Generation")
    plt.ylabel("Fitness")
    plt.show()


def save_results(schedule: Schedule, generations: int, 
                 best_history, avg_history, worst_history):
    """Save the best schedule and fitness data to files."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save schedule
    filename = f"best_schedule_{timestamp}.txt"
    with open(filename, 'w') as f:
        f.write(str(schedule))
        f.write(f"\n\nTotal Generations: {generations}\n")
        f.write(f"Final Fitness: {schedule.fitness:.3f}\n")
    
    print(f"\nBest schedule saved to: {filename}")
    
    # Save fitness history to CSV
    csv_filename = f"fitness_history_{timestamp}.csv"
    with open(csv_filename, 'w') as f:
        f.write("Generation,Best,Average,Worst\n")
        for i, (b, a, w) in enumerate(zip(best_history, avg_history, worst_history), 1):
            f.write(f"{i},{b:.6f},{a:.6f},{w:.6f}\n")
    
    print(f"Fitness history saved to: {csv_filename}")
    
    # Print schedule to console
    print("\n" + "=" * 80)
    print("BEST SCHEDULE")
    print("=" * 80)
    print(schedule)


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    # Set random seed for reproducibility (optional)
    random.seed(42)
    np.random.seed(42)
    
    # Run the genetic algorithm
    best_schedule, best_history, avg_history = run_genetic_algorithm(
        population_size=500,
        initial_mutation_rate=0.01,
        min_generations=100,
        improvement_threshold=0.01
    )
    
    print("\n" + "=" * 80)
    print("Program completed successfully!")
    print("=" * 80)
