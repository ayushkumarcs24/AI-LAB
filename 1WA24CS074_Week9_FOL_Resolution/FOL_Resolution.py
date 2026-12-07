"""
Name : Ayush Kumar
USN  : 1WA24CS074

Week-9 AI Lab: Prove a query from a First Order Logic knowledge base
using Resolution (refutation).

Given:
  a. John likes all kinds of food.
  b. Apple and vegetables are food.
  c. Anything anyone eats and is not killed is food.
  d. Anil eats peanuts and is still alive.
  e. Harry eats everything that Anil eats.
  f. Anyone who is alive implies not killed.
  g. Anyone who is not killed implies alive.
Prove: John likes peanuts.

Representation (already converted to CNF):
  literal  -> (negated?, predicate, args...)   e.g. (True, "Food", "x") is ~Food(x)
  clause   -> list of literals (an OR of literals)
  variable -> lowercase name, constant -> Capitalised name
"""
from itertools import count


def is_var(t):
    return t[0].islower()


def show(t):
    """Print renamed variables (x12) as their original name (x)."""
    return t.rstrip("0123456789") if is_var(t) else t


def lit_str(l):
    return ("~" if l[0] else "") + f"{l[1]}({', '.join(show(t) for t in l[2:])})"


def clause_str(c):
    return " OR ".join(lit_str(l) for l in c) if c else "{}  (empty clause)"


# ------------------------------------------------------------ unification
def unify(a, b, theta):
    """Unify two argument lists; return substitution dict or None."""
    theta = dict(theta)
    for x, y in zip(a, b):
        x, y = theta.get(x, x), theta.get(y, y)
        if x == y:
            continue
        if is_var(x):
            theta[x] = y
        elif is_var(y):
            theta[y] = x
        else:
            return None
    # resolve chains like x -> y -> Anil
    for k in theta:
        while theta[k] in theta:
            theta[k] = theta[theta[k]]
    return theta


def subst(lit, theta):
    return (lit[0], lit[1]) + tuple(theta.get(t, t) for t in lit[2:])


_ids = count(1)


def standardise(clause):
    """Rename variables so two clauses never share a variable name."""
    n = next(_ids)
    ren = {t: f"{t}{n}" for l in clause for t in l[2:] if is_var(t)}
    return [subst(l, ren) for l in clause]


def resolve(c1, c2):
    """Return list of (resolvent, theta) for every complementary pair."""
    out = []
    a, b = standardise(c1), standardise(c2)
    for l1 in a:
        for l2 in b:
            if l1[0] != l2[0] and l1[1] == l2[1] and len(l1) == len(l2):
                theta = unify(l1[2:], l2[2:], {})
                if theta is None:
                    continue
                rest = [subst(l, theta) for l in a if l != l1] + \
                       [subst(l, theta) for l in b if l != l2]
                res = []
                for l in rest:                       # remove duplicates
                    if l not in res:
                        res.append(l)
                out.append((res, theta))
    return out


def canon(c):
    """Canonical form (variables renamed) used to detect repeated clauses."""
    ren, k = {}, 0
    out = []
    for l in sorted(c, key=lambda l: (l[1], l[0])):
        args = []
        for t in l[2:]:
            if is_var(t):
                if t not in ren:
                    ren[t] = f"v{k}"; k += 1
                args.append(ren[t])
            else:
                args.append(t)
        out.append((l[0], l[1]) + tuple(args))
    return tuple(sorted(out))


# ------------------------------------------------------------ resolution
def resolution(kb, goal_negation):
    clauses = [(c, None) for c in kb] + [(goal_negation, None)]
    names = [f"C{i+1}" for i in range(len(clauses))]
    seen = {canon(c) for c, _ in clauses}
    support = [len(clauses) - 1]          # set of support: start from ~goal

    while support:
        new_support = []
        for i in support:
            for j in range(len(clauses)):
                if i == j:
                    continue
                for res, theta in resolve(clauses[i][0], clauses[j][0]):
                    key = canon(res)
                    if key in seen:
                        continue
                    seen.add(key)
                    clauses.append((res, (i, j, theta)))
                    names.append(f"R{len(clauses) - len(kb) - 1}")
                    new_support.append(len(clauses) - 1)
                    if not res:
                        return clauses, names, len(clauses) - 1
        support = new_support
    return clauses, names, None


def proof_steps(clauses, idx, steps):
    """Collect, in order, only the resolution steps used to reach clause idx."""
    parent = clauses[idx][1]
    if parent is None:
        return
    i, j, theta = parent
    proof_steps(clauses, i, steps)
    proof_steps(clauses, j, steps)
    if idx not in [s[0] for s in steps]:
        steps.append((idx, i, j, theta))


if __name__ == "__main__":
    print("=" * 55)
    print("Name : Ayush Kumar")
    print("USN  : 1WA24CS074")
    print("Experiment: FOL - Resolution")
    print("=" * 55)

    T, F = True, False
    kb = [
        [(T, "Food", "x"), (F, "Likes", "John", "x")],
        [(F, "Food", "Apple")],
        [(F, "Food", "Vegetables")],
        [(T, "Eats", "y", "z"), (F, "Killed", "y"), (F, "Food", "z")],
        [(F, "Eats", "Anil", "Peanuts")],
        [(F, "Alive", "Anil")],
        [(T, "Eats", "Anil", "w"), (F, "Eats", "Harry", "w")],
        [(T, "Alive", "g"), (T, "Killed", "g")],
        [(F, "Killed", "k"), (F, "Alive", "k")],
    ]
    query = (F, "Likes", "John", "Peanuts")
    negated = [(not query[0],) + query[1:]]

    print("\nQuery : " + lit_str(query))
    print("\nKnowledge base in CNF (with negated query):")
    for i, c in enumerate(kb + [negated]):
        print(f"  C{i+1:<2}: {clause_str(c)}")

    clauses, names, empty = resolution(kb, negated)

    print("\nResolution process:")
    if empty is None:
        print("  No more resolution is possible.")
        print("\nConclusion cannot be proved.")
    else:
        steps = []
        proof_steps(clauses, empty, steps)
        label = {}
        for n, (idx, i, j, theta) in enumerate(steps, 1):
            label[idx] = f"Step{n}"
            a = label.get(i, names[i])
            b = label.get(j, names[j])
            sub = {k.rstrip("0123456789"): v for k, v in theta.items()
                   if not is_var(v)}
            print(f"\n {n}) Resolve {a} and {b}")
            print(f"    {clause_str(clauses[i][0])}")
            print(f"    {clause_str(clauses[j][0])}")
            print(f"    Substitution : {sub if sub else '{}'}")
            print(f"    Resolvent    : {clause_str(clauses[idx][0])}")
        print("\nEmpty clause derived -> contradiction.")
        print(f"Conclusion proved: {lit_str(query)}  (John likes peanuts)")
    print("=" * 55)
