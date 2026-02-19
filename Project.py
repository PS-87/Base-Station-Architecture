import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import math
from matplotlib.lines import Line2D

# --------------------------
# 1️⃣ User input: number of users
num_users = int(input("Enter the number of users: "))

# Map and tower parameters
map_size = 1000  # meters
tower_radius = 300  # meters

# Towers at 4 corners
tower_positions_dict = {
    'T1': (map_size*0.25, map_size*0.25),
    'T2': (map_size*0.75, map_size*0.25),
    'T3': (map_size*0.25, map_size*0.75),
    'T4': (map_size*0.75, map_size*0.75)
}
tower_positions_list = list(tower_positions_dict.values())

# Refresh time in seconds
refresh_time_sec = 1000
refresh_time_hr = refresh_time_sec / 3600  # hours

# --------------------------
# Functions
def is_within_radius(point, tower_position, radius):
    return math.dist(point, tower_position) <= radius

def get_tower_coverage(point, tower_positions, radius):
    covered = []
    for i, tower in enumerate(tower_positions):
        if is_within_radius(point, tower, radius):
            covered.append(i)
    return covered

def get_user_color(point, tower_positions, radius):
    covered = get_tower_coverage(point, tower_positions, radius)
    if len(covered) == 1:
        return 'green'
    elif len(covered) > 1:
        return 'blue'
    else:
        return 'red'

def get_user_assigned_tower(point, tower_positions, radius):
    min_dist = float('inf')
    assigned = 'Out of Service'
    for name, pos in tower_positions_dict.items():
        if is_within_radius(point, pos, radius):
            dist = math.dist(point, pos)
            if dist < min_dist:
                min_dist = dist
                assigned = name
    return assigned

def move_users_option_c(positions, displacement_per_refresh):
    max_step = tower_radius / 2  # Option C
    steps = np.random.uniform(-max_step, max_step, size=positions.shape)
    new_positions = positions + steps
    new_positions[:,0] = np.clip(new_positions[:,0], 0, map_size)
    new_positions[:,1] = np.clip(new_positions[:,1], 0, map_size)
    return new_positions

# --------------------------
# Initialize user positions
user_positions = np.random.uniform(0, map_size, size=(num_users, 2))
user_colors = [get_user_color(p, tower_positions_list, tower_radius) for p in user_positions]
user_assigned_towers = [get_user_assigned_tower(p, tower_positions_list, tower_radius) for p in user_positions]

# --------------------------
# Plotting function (users as colored numbers)
def plot_positions_numbers(ax, positions, colors, title=""):
    ax.clear()
    ax.add_patch(patches.Rectangle((0,0), map_size, map_size, fill=False, edgecolor='black'))
    # Draw towers
    for name, pos in tower_positions_dict.items():
        ax.add_patch(patches.Circle(pos, tower_radius, fill=False, edgecolor='black'))
        ax.plot(pos[0], pos[1], 'o', color='black')
        ax.text(pos[0], pos[1]-20, name, ha='center', va='top')
    # Users as colored numbers (smaller font)
    for i, (pos, color) in enumerate(zip(positions, colors), start=1):
        ax.text(pos[0], pos[1], str(i), color=color, fontsize=7, ha='center', va='center', fontweight='bold')
    ax.set_xlim(0, map_size)
    ax.set_ylim(0, map_size)
    ax.set_aspect('equal', 'box')
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(title)
    # Legend
    legend_elements = [
        Line2D([0],[0], marker='o', color='w', label='Under single tower', markerfacecolor='green', markersize=8),
        Line2D([0],[0], marker='o', color='w', label='Covered by 2+ towers', markerfacecolor='blue', markersize=8),
        Line2D([0],[0], marker='o', color='w', label='Outside coverage', markerfacecolor='red', markersize=8)
    ]
    ax.legend(handles=legend_elements, loc='upper right')
    ax.text(0, -50, f"Refresh time = {refresh_time_sec} sec", fontsize=9)

# --------------------------
# 2️⃣ Initial plot
fig, ax = plt.subplots(1,1, figsize=(8,8))
plot_positions_numbers(ax, user_positions, user_colors, title="Initial User Positions")
plt.pause(0.1)

# --------------------------
# 3️⃣ Ask speed in km/h after first plot
speed_kmph = float(input("Enter user speed in km/h: "))
displacement_per_refresh = speed_kmph * refresh_time_hr * 1000  # km/h → meters per refresh

# --------------------------
# Move once and show first move plot immediately
user_positions = move_users_option_c(user_positions, displacement_per_refresh)
user_colors = [get_user_color(p, tower_positions_list, tower_radius) for p in user_positions]
prev_assigned_towers = user_assigned_towers.copy()
user_assigned_towers = [get_user_assigned_tower(p, tower_positions_list, tower_radius) for p in user_positions]

fig2, ax2 = plt.subplots(1,1, figsize=(8,8))
plot_positions_numbers(ax2, user_positions, user_colors, title="User Positions after 1 Move")

# Print changes from initial to first move
changes_dict = {}
for i, (prev, new) in enumerate(zip(prev_assigned_towers, user_assigned_towers), start=1):
    if prev != new:
        key = f"{prev}->{new}"
        if key not in changes_dict:
            changes_dict[key] = []
        changes_dict[key].append(i)

if changes_dict:
    print(f"\nUsers that changed coverage after 1st move:")
    for k, v in changes_dict.items():
        print(f"{k} : {v}")
else:
    print("\nNo users changed coverage after 1st move.")

# --------------------------
# 4️⃣ Refresh / Exit loop
refresh_count = 1
prev_assigned_towers = user_assigned_towers.copy()
while True:
    choice = input("R to Refresh or E to Exit: ").strip().lower()
    if choice == 'r':
        refresh_count += 1
        user_positions = move_users_option_c(user_positions, displacement_per_refresh)
        user_colors = [get_user_color(p, tower_positions_list, tower_radius) for p in user_positions]

        new_assigned = [get_user_assigned_tower(p, tower_positions_list, tower_radius) for p in user_positions]
        changes_dict = {}
        for i, (prev, new) in enumerate(zip(prev_assigned_towers, new_assigned), start=1):
            if prev != new:
                key = f"{prev}->{new}"
                if key not in changes_dict:
                    changes_dict[key] = []
                changes_dict[key].append(i)

        if changes_dict:
            print(f"\nUsers that changed coverage after move {refresh_count}:")
            for k, v in changes_dict.items():
                print(f"{k} : {v}")
        else:
            print(f"\nNo users changed coverage after move {refresh_count}.")

        prev_assigned_towers = new_assigned.copy()
        user_assigned_towers = new_assigned.copy()

        fig_new, ax_new = plt.subplots(1,1, figsize=(8,8))
        plot_positions_numbers(ax_new, user_positions, user_colors, title=f"User Positions after {refresh_count} Move(s)")
        plt.pause(0.1)

    elif choice == 'e':
        print("Exiting simulation.")
        plt.close('all')
        break
    else:
        print("Invalid input. Enter 'R' to refresh or 'E' to exit.")