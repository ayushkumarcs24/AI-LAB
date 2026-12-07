r"""
Name : Ayush Kumar
USN  : 1WA24CS074

Week-10 AI Lab: Adversarial search - Alpha-Beta Pruning

Game tree (depth 3, binary):
                       Root (MAX)
              /                        \
          A (MIN)                     B (MIN)
        /        \                  /         \
    C (MAX)     D (MAX)          E (MAX)      F (MAX)
    /    \      /    \          /    \       /    \
   10     9    14     18        5      4     50      3
"""
import math

# leaf values from left to right
LEAVES = [10, 9, 14, 18, 5, 4, 50, 3]
DEPTH = 3

visited, path_of = [], {}


def alpha_beta(depth, index, is_max, alpha, beta, path):
    """Return the minimax value of the node using alpha-beta cut-offs."""
    if depth == DEPTH:                              # terminal node
        value = LEAVES[index]
        visited.append(value)
        path_of[index] = path
        return value, index

    if is_max:
        v, best = -math.inf, None
        for k, side in enumerate(("Left", "Right")):
            child, leaf = alpha_beta(depth + 1, index * 2 + k, False,
                                     alpha, beta, path + [side])
            if child > v:
                v, best = child, leaf
            if v >= beta:                           # beta cut-off
                return v, best
            alpha = max(alpha, v)
        return v, best
    else:
        v, best = math.inf, None
        for k, side in enumerate(("Left", "Right")):
            child, leaf = alpha_beta(depth + 1, index * 2 + k, True,
                                     alpha, beta, path + [side])
            if child < v:
                v, best = child, leaf
            if v <= alpha:                          # alpha cut-off
                return v, best
            beta = min(beta, v)
        return v, best


if __name__ == "__main__":
    print("=" * 50)
    print("Name : Ayush Kumar")
    print("USN  : 1WA24CS074")
    print("Experiment: Alpha-Beta Pruning")
    print("=" * 50)
    print("Leaf nodes (left to right):", LEAVES)

    value, leaf = alpha_beta(0, 0, True, -math.inf, math.inf, [])

    pruned = [LEAVES[i] for i in range(len(LEAVES)) if i not in path_of]
    print("\nFinal Result")
    print("Root node value      :", value)
    print("Optimal path         : Root -> " + " -> ".join(path_of[leaf])
          + f" -> {LEAVES[leaf]}")
    print("Visited leaf nodes   :", visited)
    print("Pruned leaf nodes    :", pruned)
    print("Total visited leaves :", len(visited))
    print("Total pruned leaves  :", len(pruned))
    print("\nConclusion: Alpha-Beta pruning implemented successfully.")
    print("Optimal root value =", value)
    print("=" * 50)
