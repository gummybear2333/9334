import random


def choose_group(p0):
    if random.random() < p0:
        return 0
    return 1


def sample_interarrival(lam, a2l, a2u):
    a1 = random.expovariate(lam)
    a2 = random.uniform(a2l, a2u)
    return a1 * a2


def sample_service_group0(alpha0, beta0, eta0):
    u = random.random()
    a = alpha0 ** (-eta0)
    b = beta0 ** (-eta0)
    x = a - u * (a - b)
    return x ** (-1.0 / eta0)


def sample_service_group1(alpha1, eta1):
    u = random.random()
    return alpha1 / ((1.0 - u) ** (1.0 / eta1))


def mean_value(nums):
    return sum(nums) / len(nums)


def main():
    random.seed(12345)

    # project parameters
    p0 = 0.81
    lam = 2.7
    a2l = 0.85
    a2u = 1.21
    alpha0 = 0.5
    beta0 = 4.7
    eta0 = 1.9
    alpha1 = 2.2
    eta1 = 2.4

    n = 100000

    groups = [choose_group(p0) for _ in range(n)]
    interarrivals = [sample_interarrival(lam, a2l, a2u) for _ in range(n)]
    g0_services = [sample_service_group0(alpha0, beta0, eta0) for _ in range(n)]
    g1_services = [sample_service_group1(alpha1, eta1) for _ in range(n)]

    group0_ratio = groups.count(0) / n
    group1_ratio = groups.count(1) / n

    print("Random number verification")
    print()
    print(f"Sample size: {n}")
    print()
    print("Group choice")
    print(f"Expected Group 0 proportion: {p0}")
    print(f"Observed Group 0 proportion: {group0_ratio:.6f}")
    print(f"Observed Group 1 proportion: {group1_ratio:.6f}")
    print()
    print("Inter-arrival times")
    print(f"Minimum: {min(interarrivals):.6f}")
    print(f"Mean: {mean_value(interarrivals):.6f}")
    print(f"All positive: {all(x > 0 for x in interarrivals)}")
    print()
    print("Group 0 service times")
    print(f"Expected range: ({alpha0}, {beta0})")
    print(f"Minimum: {min(g0_services):.6f}")
    print(f"Maximum: {max(g0_services):.6f}")
    print(f"All within range: {all(alpha0 < x < beta0 for x in g0_services)}")
    print()
    print("Group 1 service times")
    print(f"Expected lower bound: > {alpha1}")
    print(f"Minimum: {min(g1_services):.6f}")
    print(f"Mean: {mean_value(g1_services):.6f}")
    print(f"All above alpha1: {all(x > alpha1 for x in g1_services)}")


if __name__ == "__main__":
    main()
