"""
Extended Analysis Tools for Genetic Scheduler
Provides additional analysis and reporting functions
"""

from genetic_scheduler import *
import csv


def analyze_schedule(schedule: Schedule) -> Dict:
    """
    Perform detailed analysis of a schedule.
    Returns a dictionary with various metrics and constraint violations.
    """
    analysis = {
        "room_conflicts": 0,
        "facilitator_overload": 0,
        "room_size_violations": 0,
        "time_violations": 0,
        "facilitator_assignments": {},
        "room_utilization": {},
        "time_utilization": {}
    }
    
    # Track room/time conflicts
    time_room_map = {}
    time_facilitator_map = {}
    facilitator_total = {}
    
    for activity, assignment in schedule.assignments.items():
        room = assignment["room"]
        time = assignment["time"]
        facilitator = assignment["facilitator"]
        enrollment = ACTIVITIES[activity]["enrollment"]
        capacity = ROOMS[room]
        
        # Track room conflicts
        key = (time, room)
        if key not in time_room_map:
            time_room_map[key] = []
        time_room_map[key].append(activity)
        
        if len(time_room_map[key]) > 1:
            analysis["room_conflicts"] += 1
        
        # Track facilitator load
        key2 = (time, facilitator)
        if key2 not in time_facilitator_map:
            time_facilitator_map[key2] = []
        time_facilitator_map[key2].append(activity)
        
        if facilitator not in facilitator_total:
            facilitator_total[facilitator] = 0
        facilitator_total[facilitator] += 1
        
        # Check room size violations
        if capacity < enrollment or capacity > 1.5 * enrollment:
            analysis["room_size_violations"] += 1
        
        # Track utilization
        if room not in analysis["room_utilization"]:
            analysis["room_utilization"][room] = 0
        analysis["room_utilization"][room] += 1
        
        if time not in analysis["time_utilization"]:
            analysis["time_utilization"][time] = 0
        analysis["time_utilization"][time] += 1
    
    # Check facilitator overload
    for facilitator, total in facilitator_total.items():
        analysis["facilitator_assignments"][facilitator] = total
        if total > 4:
            analysis["facilitator_overload"] += 1
    
    return analysis


def print_detailed_report(schedule: Schedule):
    """Print a comprehensive report about the schedule."""
    print("\n" + "=" * 80)
    print("DETAILED SCHEDULE ANALYSIS")
    print("=" * 80)
    
    analysis = analyze_schedule(schedule)
    
    print("\n--- CONSTRAINT VIOLATIONS ---")
    print(f"Room Conflicts: {analysis['room_conflicts']}")
    print(f"Facilitator Overload: {analysis['facilitator_overload']}")
    print(f"Room Size Violations: {analysis['room_size_violations']}")
    
    print("\n--- FACILITATOR WORKLOAD ---")
    for facilitator in sorted(FACILITATORS):
        count = analysis['facilitator_assignments'].get(facilitator, 0)
        print(f"{facilitator:12}: {count} activities")
    
    print("\n--- ROOM UTILIZATION ---")
    for room in sorted(ROOMS.keys()):
        count = analysis['room_utilization'].get(room, 0)
        print(f"{room:15}: {count} activities")
    
    print("\n--- TIME SLOT UTILIZATION ---")
    for time in TIMES:
        count = analysis['time_utilization'].get(time, 0)
        print(f"{time:8}: {count} activities")
    
    print("\n--- ACTIVITY DETAILS ---")
    print(f"{'Activity':<12} | {'Time':<8} | {'Room':<15} | {'Facilitator':<10} | {'Status'}")
    print("-" * 80)
    
    for activity in sorted(ACTIVITY_NAMES):
        assignment = schedule.assignments[activity]
        room = assignment["room"]
        time = assignment["time"]
        facilitator = assignment["facilitator"]
        enrollment = ACTIVITIES[activity]["enrollment"]
        capacity = ROOMS[room]
        
        # Check status
        status = []
        if capacity < enrollment:
            status.append("ROOM_TOO_SMALL")
        elif capacity > 1.5 * enrollment:
            status.append("ROOM_TOO_BIG")
        
        if facilitator in ACTIVITIES[activity]["preferred"]:
            status.append("PREF_FAC")
        elif facilitator in ACTIVITIES[activity]["other"]:
            status.append("OTHER_FAC")
        else:
            status.append("NO_MATCH_FAC")
        
        status_str = ", ".join(status) if status else "OK"
        
        print(f"{activity:<12} | {time:<8} | {room:<15} | {facilitator:<10} | {status_str}")
    
    print("\n" + "=" * 80)


def compare_schedules(schedule1: Schedule, schedule2: Schedule):
    """Compare two schedules and show differences."""
    print("\n" + "=" * 80)
    print("SCHEDULE COMPARISON")
    print("=" * 80)
    print(f"Schedule 1 Fitness: {schedule1.fitness:.3f}")
    print(f"Schedule 2 Fitness: {schedule2.fitness:.3f}")
    print(f"Difference: {schedule2.fitness - schedule1.fitness:.3f}")
    
    print("\n--- DIFFERENCES ---")
    for activity in ACTIVITY_NAMES:
        a1 = schedule1.assignments[activity]
        a2 = schedule2.assignments[activity]
        
        if a1 != a2:
            print(f"\n{activity}:")
            if a1["room"] != a2["room"]:
                print(f"  Room: {a1['room']} -> {a2['room']}")
            if a1["time"] != a2["time"]:
                print(f"  Time: {a1['time']} -> {a2['time']}")
            if a1["facilitator"] != a2["facilitator"]:
                print(f"  Facilitator: {a1['facilitator']} -> {a2['facilitator']}")


def export_schedule_csv(schedule: Schedule, filename: str = "schedule_export.csv"):
    """Export schedule to CSV format."""
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Activity", "Time", "Room", "Capacity", "Enrollment", 
                        "Facilitator", "Preference"])
        
        for activity in sorted(ACTIVITY_NAMES):
            assignment = schedule.assignments[activity]
            room = assignment["room"]
            time = assignment["time"]
            facilitator = assignment["facilitator"]
            enrollment = ACTIVITIES[activity]["enrollment"]
            capacity = ROOMS[room]
            
            if facilitator in ACTIVITIES[activity]["preferred"]:
                pref = "Preferred"
            elif facilitator in ACTIVITIES[activity]["other"]:
                pref = "Other"
            else:
                pref = "None"
            
            writer.writerow([activity, time, room, capacity, enrollment, 
                           facilitator, pref])
    
    print(f"Schedule exported to: {filename}")


def print_schedule_by_facilitator(schedule: Schedule):
    """Print schedule grouped by facilitator."""
    print("\n" + "=" * 80)
    print("SCHEDULE BY FACILITATOR")
    print("=" * 80)
    
    # Group activities by facilitator
    fac_schedule = {}
    for activity, assignment in schedule.assignments.items():
        facilitator = assignment["facilitator"]
        if facilitator not in fac_schedule:
            fac_schedule[facilitator] = []
        fac_schedule[facilitator].append((activity, assignment))
    
    for facilitator in sorted(FACILITATORS):
        if facilitator in fac_schedule:
            print(f"\n{facilitator}:")
            print("-" * 80)
            
            activities = fac_schedule[facilitator]
            # Sort by time
            activities.sort(key=lambda x: TIMES.index(x[1]["time"]))
            
            for activity, assignment in activities:
                time = assignment["time"]
                room = assignment["room"]
                enrollment = ACTIVITIES[activity]["enrollment"]
                print(f"  {time:<8} | {activity:<12} | {room:<15} | Enrollment: {enrollment}")
        else:
            print(f"\n{facilitator}:")
            print("-" * 80)
            print("  No assignments")


def print_schedule_by_room(schedule: Schedule):
    """Print schedule grouped by room."""
    print("\n" + "=" * 80)
    print("SCHEDULE BY ROOM")
    print("=" * 80)
    
    # Group activities by room
    room_schedule = {}
    for activity, assignment in schedule.assignments.items():
        room = assignment["room"]
        if room not in room_schedule:
            room_schedule[room] = []
        room_schedule[room].append((activity, assignment))
    
    for room in sorted(ROOMS.keys()):
        capacity = ROOMS[room]
        print(f"\n{room} (Capacity: {capacity}):")
        print("-" * 80)
        
        if room in room_schedule:
            activities = room_schedule[room]
            # Sort by time
            activities.sort(key=lambda x: TIMES.index(x[1]["time"]))
            
            for activity, assignment in activities:
                time = assignment["time"]
                facilitator = assignment["facilitator"]
                enrollment = ACTIVITIES[activity]["enrollment"]
                utilization = (enrollment / capacity) * 100
                print(f"  {time:<8} | {activity:<12} | {facilitator:<10} | "
                      f"Enrollment: {enrollment} ({utilization:.1f}% utilization)")
        else:
            print("  No assignments")


if __name__ == "__main__":
    print("Loading best schedule from most recent run...")
    
    # Find most recent schedule file
    import os
    import glob
    
    files = glob.glob("best_schedule_*.txt")
    if not files:
        print("No schedule files found. Run genetic_scheduler.py first.")
    else:
        # For demonstration, create and analyze a random schedule
        print("\nGenerating a sample schedule for analysis...")
        schedule = Schedule()
        schedule.calculate_fitness()
        
        print_detailed_report(schedule)
        print_schedule_by_facilitator(schedule)
        print_schedule_by_room(schedule)
        
        export_schedule_csv(schedule, "sample_schedule.csv")
