import math
import pathlib

# https://adventofcode.com/2026/day/1
# input_list = pathlib.Path("example1.txt").read_text().strip().split("\n")
input_list = pathlib.Path("input1.txt").read_text().strip().split("\n")

container_map = {}
for container in input_list:
    container_id = int(container.strip())
    if container_id in container_map:
        container_map[container_id] += 1
    else:
        container_map[container_id] = 1

# Part 1
# result = math.prod(sorted(container_map, key=lambda key: container_map[key], reverse=True)[:3])
result = math.prod(sorted(container_map, key=lambda key: container_map[key])[:3])
print(result)
