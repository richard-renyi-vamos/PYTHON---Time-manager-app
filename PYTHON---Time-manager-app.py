import csv
import os
from datetime import datetime

# --- Configuration ---
LOG_FILE = 'time_log.csv'
FIELDNAMES = ['Task_Name', 'Start_Time', 'End_Time', 'Duration_Minutes']
CURRENT_TASK = None # Stores the name of the currently running task

# --- Helper Functions ---

def ensure_log_file_exists():
    """Checks if the log file exists and creates it with headers if it doesn't."""
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, mode='w', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
            writer.writeheader()
        print(f"Created new log file: {LOG_FILE}")

def start_task(task_name):
    """Starts a new time tracking session."""
    global CURRENT_TASK
    if CURRENT_TASK:
        print(f"\n🛑 Error: Task '{CURRENT_TASK}' is already running. Please stop it first.")
        return

    # Normalize the task name
    task_name = task_name.strip()
    if not task_name:
        print("\n🛑 Error: Task name cannot be empty.")
        return

    CURRENT_TASK = (task_name, datetime.now())
    print(f"\n🟢 Started task: **{task_name}** at {CURRENT_TASK[1].strftime('%H:%M:%S')}")
    print("Type 'stop' or 's' to end this task.")

def stop_task():
    """Stops the current time tracking session and logs the data."""
    global CURRENT_TASK
    if not CURRENT_TASK:
        print("\n🛑 Error: No task is currently running.")
        return

    task_name, start_time = CURRENT_TASK
    end_time = datetime.now()
    
    # Calculate duration
    duration = end_time - start_time
    duration_minutes = duration.total_seconds() / 60
    
    # Log the entry
    entry = {
        'Task_Name': task_name,
        'Start_Time': start_time.strftime('%Y-%m-%d %H:%M:%S'),
        'End_Time': end_time.strftime('%Y-%m-%d %H:%M:%S'),
        'Duration_Minutes': round(duration_minutes, 2)
    }
    
    with open(LOG_FILE, mode='a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=FIELDNAMES)
        writer.writerow(entry)

    print(f"\n✅ Task **{task_name}** stopped.")
    print(f"   Duration: {round(duration_minutes, 2)} minutes.")
    print(f"   Data logged to {LOG_FILE}.")
    
    CURRENT_TASK = None # Clear the current task

def view_summary():
    """Reads the log file and prints a summary of total time per task."""
    try:
        with open(LOG_FILE, mode='r', newline='') as file:
            reader = csv.DictReader(file, fieldnames=FIELDNAMES)
            # Skip header
            next(reader, None) 
            
            # Dictionary to accumulate total time for each task
            task_totals = {}
            total_logged_time = 0.0

            for row in reader:
                try:
                    duration = float(row['Duration_Minutes'])
                    task_name = row['Task_Name']
                    
                    task_totals[task_name] = task_totals.get(task_name, 0) + duration
                    total_logged_time += duration
                except ValueError:
                    # Handle rows where Duration_Minutes is not a valid number
                    continue

        if not task_totals:
            print("\nℹ️ No tasks logged yet.")
            return

        print("\n--- 📊 Time Management Summary ---")
        for task, minutes in task_totals.items():
            hours = minutes / 60
            # Formats minutes and hours nicely
            print(f"**{task}:** {round(minutes, 2)} min / {round(hours, 2)} hours")
        
        print("---------------------------------")
        print(f"Total Logged Time: {round(total_logged_time, 2)} minutes ({round(total_logged_time/60, 2)} hours)")
        print("---------------------------------")

    except FileNotFoundError:
        print(f"\n🛑 Log file '{LOG_FILE}' not found. Start a task to create it.")

def display_status():
    """Shows the current running task."""
    global CURRENT_TASK
    if CURRENT_TASK:
        task_name, start_time = CURRENT_TASK
        elapsed = datetime.now() - start_time
        # Convert duration to HH:MM:SS format
        seconds = int(elapsed.total_seconds
