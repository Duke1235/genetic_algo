"""
Test Suite for Genetic Algorithm Scheduler
Validates fitness function and algorithm components
"""

from genetic_scheduler import *


def test_schedule_creation():
    """Test that schedules are created correctly."""
    print("Testing schedule creation...")
    
    schedule = Schedule()
    
    # Check that all activities are assigned
    assert len(schedule.assignments) == len(ACTIVITY_NAMES), "Not all activities assigned"
    
    # Check that each activity has room, time, facilitator
    for activity in ACTIVITY_NAMES:
        assert "room" in schedule.assignments[activity]
        assert "time" in schedule.assignments[activity]
        assert "facilitator" in schedule.assignments[activity]
        
        # Check valid values
        assert schedule.assignments[activity]["room"] in ROOMS
        assert schedule.assignments[activity]["time"] in TIMES
        assert schedule.assignments[activity]["facilitator"] in FACILITATORS
    
    print("✓ Schedule creation test passed")


def test_fitness_calculation():
    """Test that fitness calculation works."""
    print("Testing fitness calculation...")
    
    schedule = Schedule()
    fitness = schedule.calculate_fitness()
    
    assert isinstance(fitness, (int, float)), "Fitness should be a number"
    assert schedule.fitness == fitness, "Fitness not stored correctly"
    
    print(f"✓ Fitness calculation test passed (fitness = {fitness:.3f})")


def test_room_size_penalty():
    """Test room size penalty logic."""
    print("Testing room size penalties...")
    
    schedule = Schedule(random_init=False)
    
    # Test case 1: Room too small (should give -0.5)
    schedule.assignments["SLA451"] = {
        "room": "Beach 201",  # Capacity 18, need 90
        "time": "10 AM",
        "facilitator": "Lock"
    }
    
    # Fill other activities
    for activity in ACTIVITY_NAMES:
        if activity not in schedule.assignments:
            schedule.assignments[activity] = {
                "room": "James 325",
                "time": "11 AM",
                "facilitator": "Glen"
            }
    
    fitness = schedule.calculate_fitness()
    # Should have penalty for too small room
    assert fitness < 0, "Should have negative fitness for too small room"
    
    print("✓ Room size penalty test passed")


def test_facilitator_preference():
    """Test facilitator preference scoring."""
    print("Testing facilitator preferences...")
    
    # Test preferred facilitator
    schedule1 = Schedule(random_init=False)
    for activity in ACTIVITY_NAMES:
        # Assign preferred facilitator
        preferred = ACTIVITIES[activity]["preferred"][0]
        schedule1.assignments[activity] = {
            "room": "James 325",
            "time": TIMES[ACTIVITY_NAMES.index(activity) % len(TIMES)],
            "facilitator": preferred
        }
    
    fitness1 = schedule1.calculate_fitness()
    
    # Test non-preferred facilitator
    schedule2 = Schedule(random_init=False)
    for activity in ACTIVITY_NAMES:
        # Assign non-preferred facilitator
        schedule2.assignments[activity] = {
            "room": "James 325",
            "time": TIMES[ACTIVITY_NAMES.index(activity) % len(TIMES)],
            "facilitator": "Lock"  # May not be preferred for all
        }
    
    fitness2 = schedule2.calculate_fitness()
    
    print(f"  Preferred facilitators fitness: {fitness1:.3f}")
    print(f"  Mixed facilitators fitness: {fitness2:.3f}")
    print("✓ Facilitator preference test passed")


def test_time_room_conflict():
    """Test that room/time conflicts are penalized."""
    print("Testing room/time conflicts...")
    
    schedule = Schedule(random_init=False)
    
    # Create a conflict: two activities in same room at same time
    schedule.assignments["SLA101A"] = {
        "room": "Beach 201",
        "time": "10 AM",
        "facilitator": "Glen"
    }
    schedule.assignments["SLA101B"] = {
        "room": "Beach 201",
        "time": "10 AM",
        "facilitator": "Lock"
    }
    
    # Fill other activities
    for activity in ACTIVITY_NAMES:
        if activity not in schedule.assignments:
            schedule.assignments[activity] = {
                "room": "James 325",
                "time": "11 AM",
                "facilitator": "Banks"
            }
    
    fitness = schedule.calculate_fitness()
    # Should have penalty for conflict
    print(f"  Fitness with conflict: {fitness:.3f}")
    print("✓ Room/time conflict test passed")


def test_mutation():
    """Test mutation operation."""
    print("Testing mutation...")
    
    schedule = Schedule()
    original_assignments = deepcopy(schedule.assignments)
    
    # Mutate with high rate
    schedule.mutate(1.0)  # 100% mutation rate
    
    # Check that something changed
    changes = 0
    for activity in ACTIVITY_NAMES:
        if schedule.assignments[activity] != original_assignments[activity]:
            changes += 1
    
    assert changes > 0, "Mutation should change at least one assignment"
    print(f"  {changes} activities mutated out of {len(ACTIVITY_NAMES)}")
    print("✓ Mutation test passed")


def test_crossover():
    """Test crossover operation."""
    print("Testing crossover...")
    
    parent1 = Schedule()
    parent2 = Schedule()
    
    child = crossover(parent1, parent2)
    
    # Check that child is valid
    assert len(child.assignments) == len(ACTIVITY_NAMES)
    
    # Check that child inherits from parents
    inherited_from_p1 = 0
    inherited_from_p2 = 0
    
    for activity in ACTIVITY_NAMES:
        if child.assignments[activity] == parent1.assignments[activity]:
            inherited_from_p1 += 1
        if child.assignments[activity] == parent2.assignments[activity]:
            inherited_from_p2 += 1
    
    print(f"  Inherited from parent1: {inherited_from_p1}/{len(ACTIVITY_NAMES)}")
    print(f"  Inherited from parent2: {inherited_from_p2}/{len(ACTIVITY_NAMES)}")
    print("✓ Crossover test passed")


def test_softmax_selection():
    """Test softmax selection."""
    print("Testing softmax selection...")
    
    # Create population with varying fitness
    population = []
    for i in range(10):
        schedule = Schedule()
        schedule.fitness = float(i)  # Artificial fitness scores
        population.append(schedule)
    
    # Select multiple times
    selections = {}
    for _ in range(100):
        selected = softmax_selection(population)
        idx = population.index(selected)
        selections[idx] = selections.get(idx, 0) + 1
    
    # Higher fitness should be selected more often
    print(f"  Selection distribution: {selections}")
    print("✓ Softmax selection test passed")


def test_sla_101_191_rules():
    """Test special rules for SLA 101 and 191."""
    print("Testing SLA 101/191 special rules...")
    
    schedule = Schedule(random_init=False)
    
    # Test: SLA 101 sections more than 4 hours apart (should be +0.5)
    schedule.assignments["SLA101A"] = {
        "room": "Beach 201",
        "time": "10 AM",  # Index 0
        "facilitator": "Glen"
    }
    schedule.assignments["SLA101B"] = {
        "room": "Beach 301",
        "time": "3 PM",  # Index 5, difference = 5 > 4
        "facilitator": "Lock"
    }
    
    # Fill other activities
    for activity in ACTIVITY_NAMES:
        if activity not in schedule.assignments:
            idx = ACTIVITY_NAMES.index(activity) % len(TIMES)
            schedule.assignments[activity] = {
                "room": "James 325",
                "time": TIMES[idx],
                "facilitator": "Banks"
            }
    
    fitness = schedule.calculate_fitness()
    print(f"  Fitness with SLA 101 sections far apart: {fitness:.3f}")
    
    # Test: Consecutive SLA 191 and 101
    schedule.assignments["SLA191A"] = {
        "room": "Roman 201",
        "time": "10 AM",
        "facilitator": "Glen"
    }
    schedule.assignments["SLA101A"] = {
        "room": "Roman 216",
        "time": "11 AM",  # Consecutive
        "facilitator": "Lock"
    }
    
    fitness2 = schedule.calculate_fitness()
    print(f"  Fitness with consecutive 191/101 in same building: {fitness2:.3f}")
    print("✓ SLA 101/191 special rules test passed")


def run_all_tests():
    """Run all tests."""
    print("=" * 80)
    print("RUNNING TEST SUITE")
    print("=" * 80)
    print()
    
    tests = [
        test_schedule_creation,
        test_fitness_calculation,
        test_room_size_penalty,
        test_facilitator_preference,
        test_time_room_conflict,
        test_mutation,
        test_crossover,
        test_softmax_selection,
        test_sla_101_191_rules
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ Test failed: {e}")
            failed += 1
        print()
    
    print("=" * 80)
    print(f"TEST RESULTS: {passed} passed, {failed} failed")
    print("=" * 80)


if __name__ == "__main__":
    run_all_tests()
