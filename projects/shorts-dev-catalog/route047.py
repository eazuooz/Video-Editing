"""Compute the numbered squares and predecessor chains shown in 047."""
from collections import deque
from heapq import heappop, heappush
from itertools import count

COURT = (
    "............",
    "..###..#....",
    ".......#....",
    ".S...#.#..G.",
    ".....#......",
    "...###.###..",
    "............",
    ".#...#..#...",
)
# One new wall blocks the upper opening.
DETOUR = COURT[:2] + (".....#.#....",) + COURT[3:]


def neighbours(board, p):
    x, y = p
    for a, b in ((x+1,y), (x,y+1), (x-1,y), (x,y-1)):
        if 0 <= b < len(board) and 0 <= a < len(board[b]) and board[b][a] != "#":
            yield a, b


def pin(board, mark):
    point, = [(x, y) for y, row in enumerate(board) for x, cell in enumerate(row) if cell == mark]
    return point


def search(board, estimate):
    start, goal = pin(board, "S"), pin(board, "G")
    order = count()
    frontier = []
    previous = {start: None}
    settled = []
    best = {}

    def add(cell, steps):
        best[cell] = steps
        left = abs(cell[0]-goal[0]) + abs(cell[1]-goal[1]) if estimate else 0
        heappush(frontier, (steps + left, next(order), cell, steps))

    add(start, 0)
    while frontier:
        priority, _, cell, steps = heappop(frontier)
        if steps != best[cell]:
            continue
        settled.append((cell, steps, priority - steps))
        if cell == goal:
            path = []
            while cell is not None:
                path.append(cell)
                cell = previous[cell]
            return settled, path[::-1]
        for other in neighbours(board, cell):
            if steps+1 < best.get(other, float("inf")):
                previous[other] = cell
                add(other, steps+1)
    return settled, []


def shared_arrows(board):
    goal = pin(board, "G")
    queue = deque([goal])
    distance, arrow = {goal: 0}, {}
    while queue:
        cell = queue.popleft()
        for other in neighbours(board, cell):
            if other not in distance:
                distance[other] = distance[cell]+1
                arrow[other] = cell
                queue.append(other)
    return distance, arrow
