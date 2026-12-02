import pathlib
from collections import Counter

WAYPOINTS = "roygbv"

def compute_map(waypoints: str) -> dict[str, dict[str, int]]:
    """
    Computes the weights map to move from a node to the other.
    
    Time Complexity: O(N^2)
    """
    directions = {}
    for start_i, start_c in enumerate(waypoints):
        directions[start_c] = {}
        for i in range(1, len(waypoints)+1):
            normalized_position = (start_i+i)%(len(waypoints))
            dest_c = waypoints[normalized_position]
            directions[start_c][dest_c] = i
    return directions

def furthest_distance_directions(waypoints: str, directions: dict[str, dict[str, int]] | None = None) -> dict[str, list[str]]:
    """
    For each node compute a the ordered list of nodes from highest to lowest move cost.
    
    Time Complexity: O(N*NlogN)
    Prob can be improved but since in the challenge `len(waypoint) << len(program)` it's not an issue in our case
    """
    if not directions:
        directions = compute_map(waypoints)  # O(N)

    furthest_map = {}
    for curr_pos in waypoints:
        furthest_map[curr_pos] = sorted(waypoints, key=lambda dest_pos: directions[curr_pos][dest_pos], reverse=True)  # O(NlogN)
    return furthest_map

def furthest_distance_directions_with_cost(waypoints: str, directions: dict[str, dict[str, int]] | None = None):
    furthest_map = furthest_distance_directions(waypoints, directions)

    return  {k: [(p, len(waypoints)-i) for i, p in enumerate(path)] for k, path in furthest_map.items()}

# https://adventofcode.com/2026/day/2
# input = pathlib.Path("example1.txt").read_text().strip()
input = pathlib.Path("input1.txt").read_text().strip()

def part1(program: str):
    """
    for each position in the program yield the cost to move to it

    Time Complexity: O(N)
    len(waypoints) << len(program) --> we can consider function on waypoints O(1)
    """
    directions = compute_map(WAYPOINTS)
    curr_pos = "r"
    for next_pos in program:
        yield directions[curr_pos][next_pos]
        curr_pos = next_pos

def part2(program: str):
    """
    Reorder given program to highest cost path

    Time Complexity: O(N^2)
    len(waypoints) << len(program) --> we can consider functions on waypoints to be O(1)

    Probably we can get to linear times since we don't care about the furthest_distance_program
    But we want to know only the cost of it so there's no need to compute the swaps
    Will maybe do that later :D
    """
    directions = compute_map(WAYPOINTS)
    furthest_dir = furthest_distance_directions(WAYPOINTS, directions)
    curr_pos = "r"
    program_list = list(program)
    for i in range(len(program)):
        candidate_i = None
        for candidate in furthest_dir[curr_pos]:  # len(furthest_dir[curr_pos])==len(waypoints) --> O(1)
            try:
                candidate_i = program_list.index(candidate, i)
            except ValueError:
                continue
            else:
                if candidate_i != i:
                    tmp = program_list[i]
                    program_list[i] = program_list[candidate_i]
                    program_list[candidate_i] = tmp
                curr_pos = candidate
                break
        else:
            break

    # Apply part 1 function to compute its cost 
    furthest_distance_program = "".join(program_list)
    return sum(part1(furthest_distance_program))

def part2_opt(program: str):
    """
    Reorder given program to highest cost path

    Time Complexity: O(N)
    len(waypoints) << len(program) --> we can consider functions on waypoints to be O(1)
    """
    directions = compute_map(WAYPOINTS)
    furthest_dir = furthest_distance_directions_with_cost(WAYPOINTS, directions)
    curr_pos = "r"
    program_counts = Counter(c for c in program if c in WAYPOINTS)  # O(N)
    while program_counts:
        for node, cost in furthest_dir[curr_pos]:
            if node in program_counts:
                if program_counts[node] > 1:
                    program_counts[node] -= 1
                else:
                    program_counts.pop(node)
                yield cost
                curr_pos = node
                break


# result = sum(part1(input))
result = sum(part2_opt(input))
print(result)
