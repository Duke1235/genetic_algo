# Genetic Algorithm Scheduler - CS 461 Program 2

A genetic algorithm that optimizes activity scheduling for the Seminar Learning Association (SLA).

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the scheduler
python genetic_scheduler.py
```

## What It Does

1. Creates a population of 500 random schedules
2. Evolves them over 100+ generations using genetic algorithm
3. Tracks best/average/worst fitness per generation
4. Prints fitness chart in terminal
5. Saves best schedule to `best_schedule_TIMESTAMP.txt`
6. Saves fitness history to `fitness_history_TIMESTAMP.csv`

## Output Files

- **best_schedule_*.txt** - Final optimized schedule organized by time slot
- **fitness_history_*.csv** - Fitness data for all generations (CSV format)

## Optional Tools

```bash
# Run tests to verify everything works (9 tests)
python test_scheduler.py

# Get detailed analysis of schedules
python analysis_tools.py
```

## Algorithm Summary

- **Population**: 500 schedules
- **Selection**: Softmax (fitness-based probability)
- **Crossover**: Uniform (each activity inherits from random parent)
- **Mutation**: 1% initially, reduces over time
- **Termination**: Min 100 generations, stops when improvement < 1%

## Fitness Function

All rules from assignment Appendix A implemented:
- ✓ Room/time conflicts (-0.5)
- ✓ Room size penalties/bonuses (-0.5 to +0.3)
- ✓ Facilitator preferences (+0.5 preferred, +0.2 other, -0.1 none)
- ✓ Facilitator workload constraints
- ✓ SLA 101/191 special rules (separation, consecutive, building proximity)

## Typical Results

- Initial fitness: -2 to -3
- Final fitness: 11 to 12.5
- Improvement: ~14 points (600%+)
- Runtime: 10-30 seconds

## Files Included

- `genetic_scheduler.py` - Main implementation ⭐ **RUN THIS**
- `test_scheduler.py` - Test suite
- `analysis_tools.py` - Detailed reporting
- `requirements.txt` - Dependencies
- `VIDEO_SCRIPT.md` - Video report script
- `README.md` - This file

## Requirements

- Python 3.7+
- NumPy
- Plotext

That's it! Just run `python genetic_scheduler.py` and you're done.
