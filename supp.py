import numpy as np


def make_states(max_n):
    states = []
    index = {}
    k = 0
    for n1 in range(max_n + 1):
        for n2 in range(max_n + 1):
            states.append((n1, n2))
            index[(n1, n2)] = k
            k += 1
    return states, index


def build_Q(lam, mu1, mu2, p1, max_n):
    p2 = 1.0 - p1
    states, idx = make_states(max_n)
    S = len(states)
    Q = np.zeros((S, S), dtype=float)

    for n1, n2 in states:
        r = idx[(n1, n2)]

        if n1 > 0:
            c = idx[(n1 - 1, n2)]
            Q[r, c] += mu1

        if n2 > 0:
            c = idx[(n1, n2 - 1)]
            Q[r, c] += mu2

        if not (n1 == max_n and n2 == max_n):
            if n1 < n2:
                if n1 < max_n:
                    c = idx[(n1 + 1, n2)]
                    Q[r, c] += lam
            elif n2 < n1:
                if n2 < max_n:
                    c = idx[(n1, n2 + 1)]
                    Q[r, c] += lam
            else:
                if n1 < max_n:
                    c = idx[(n1 + 1, n2)]
                    Q[r, c] += lam * p1
                if n2 < max_n:
                    c = idx[(n1, n2 + 1)]
                    Q[r, c] += lam * p2

        Q[r, r] = -np.sum(Q[r, :])

    return Q, states, idx


def solve_pi(Q):
    S = Q.shape[0]
    A = Q.T.copy()
    b = np.zeros(S, dtype=float)
    A[-1, :] = 1.0
    b[-1] = 1.0
    pi = np.linalg.solve(A, b)
    pi = np.where(np.abs(pi) < 1e-15, 0.0, pi)
    pi = np.clip(pi, 0.0, None)
    pi = pi / np.sum(pi)
    return pi


def prob(pi, states, cond):
    s = 0.0
    for k in range(len(states)):
        if cond(states[k]):
            s += pi[k]
    return s


def print_grid(pi, idx, max_n):
    print("Steady-state probabilities π(n1,n2)")
    header = "      "
    for n2 in range(max_n + 1):
        header += f"n2={n2}      "
    print(header)
    for n1 in range(max_n + 1):
        row = f"n1={n1}  "
        for n2 in range(max_n + 1):
            row += f"{pi[idx[(n1, n2)]]:0.6f}  "
        print(row)


def main():
    lam = 5.3
    mu1 = 3.9
    mu2 = 4.3
    p1 = 0.3
    max_n = 3

    Q, states, idx = build_Q(lam, mu1, mu2, p1, max_n)
    pi = solve_pi(Q)

    res = pi @ Q
    print(f"sum(pi) = {pi.sum():.12f}")
    print(f"max|piQ| = {np.max(np.abs(res)):.3e}\n")

    print_grid(pi, idx, max_n)
    print()

    p_reject = pi[idx[(max_n, max_n)]]
    p_n1_busy = prob(pi, states, lambda s: s[0] > 0)
    p_n2_busy = prob(pi, states, lambda s: s[1] > 0)

    X1 = mu1 * p_n1_busy
    X2 = mu2 * p_n2_busy
    X = lam * (1.0 - p_reject)

    L1 = 0.0
    L = 0.0
    for k in range(len(states)):
        n1, n2 = states[k]
        L1 += pi[k] * n1
        L += pi[k] * (n1 + n2)

    R1 = L1 / X1 if X1 > 0 else float("inf")
    R = L / X if X > 0 else float("inf")

    print("Metrics")
    print(f"P(reject) = π(3,3) = {p_reject:.6f}")
    print(f"Core1 throughput X1 = {X1:.6f}")
    print(f"Core2 throughput X2 = {X2:.6f}")
    print(f"System throughput X = {X:.6f}")
    print(f"Check X1 + X2 = {X1 + X2:.6f}")
    print(f"Core1 mean response time R1 = {R1:.6f}")
    print(f"System mean response time R = {R:.6f}")


if __name__ == "__main__":
    main()
