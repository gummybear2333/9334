import random
import math
from collections import deque

INF = float("inf")


class Job:
    def __init__(self, arrival_time, service_time, group_type):
        self.arrival_time = arrival_time
        self.service_time = service_time
        self.group_type = group_type  # 0 or 1

        self.departure_time = None
        self.job_class = None  # "0", "1", or "r0"
        self.was_killed = False

    def response_time(self):
        return self.departure_time - self.arrival_time


class Server:
    def __init__(self, group_id):
        self.group_id = group_id
        self.busy = False
        self.job = None
        self.next_departure_time = INF
        self.will_kill = False

    def assign_job(self, job, now, tlimit):
        self.busy = True
        self.job = job

        if self.group_id == 0:
            if job.service_time <= tlimit:
                self.next_departure_time = now + job.service_time
                self.will_kill = False
            else:
                self.next_departure_time = now + tlimit
                self.will_kill = True
        else:
            self.next_departure_time = now + job.service_time
            self.will_kill = False

    def clear(self):
        self.busy = False
        self.job = None
        self.next_departure_time = INF
        self.will_kill = False


def choose_group(p0):
    r = random.random()
    if r < p0:
        return 0
    else:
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


def find_idle_server(servers, group_id):
    for s in servers:
        if s.group_id == group_id and not s.busy:
            return s
    return None


def send_job_to_server(servers, group_id, job, now, tlimit):
    s = find_idle_server(servers, group_id)
    if s is None:
        return False
    s.assign_job(job, now, tlimit)
    return True


def move_queue_to_server(queue_obj, servers, group_id, now, tlimit):
    s = find_idle_server(servers, group_id)
    if s is None:
        return False
    if len(queue_obj) == 0:
        return False

    job = queue_obj.popleft()
    s.assign_job(job, now, tlimit)
    return True


def next_departure(servers):
    best_server = None
    best_time = INF

    for s in servers:
        if s.next_departure_time < best_time:
            best_time = s.next_departure_time
            best_server = s

    return best_server, best_time


def handle_departure(server, servers, q0, q1, now, tlimit, finished_jobs):
    old_group = server.group_id
    job = server.job
    killed = old_group == 0 and server.will_kill

    server.clear()

    if killed:
        job.was_killed = True
        job.job_class = "r0"

        ok = send_job_to_server(servers, 1, job, now, tlimit)
        if not ok:
            q1.append(job)
    else:
        if job.was_killed:
            job.job_class = "r0"
        elif old_group == 0:
            job.job_class = "0"
        else:
            job.job_class = "1"

        job.departure_time = now
        finished_jobs.append(job)

    if old_group == 0:
        move_queue_to_server(q0, servers, 0, now, tlimit)
    else:
        move_queue_to_server(q1, servers, 1, now, tlimit)


def run_one_time(
    n, n0, tlimit, time_end, lam, a2l, a2u, p0, alpha0, beta0, eta0, alpha1, eta1
):
    servers = []

    for _ in range(n0):
        servers.append(Server(0))
    for _ in range(n - n0):
        servers.append(Server(1))

    q0 = deque()
    q1 = deque()
    finished_jobs = []

    next_arrival_time = sample_interarrival(lam, a2l, a2u)

    while True:
        dep_server, dep_time = next_departure(servers)
        event_time = min(next_arrival_time, dep_time)

        if event_time == INF or event_time > time_end:
            break

        if next_arrival_time < dep_time:
            now = next_arrival_time

            group_type = choose_group(p0)
            if group_type == 0:
                service_time = sample_service_group0(alpha0, beta0, eta0)
            else:
                service_time = sample_service_group1(alpha1, eta1)

            job = Job(now, service_time, group_type)

            ok = send_job_to_server(servers, group_type, job, now, tlimit)
            if not ok:
                if group_type == 0:
                    q0.append(job)
                else:
                    q1.append(job)

            next_arrival_time = now + sample_interarrival(lam, a2l, a2u)

        else:
            now = dep_time
            handle_departure(dep_server, servers, q0, q1, now, tlimit, finished_jobs)

    t0_list = []
    t1_list = []

    for job in finished_jobs:
        rt = job.response_time()
        if job.job_class == "0":
            t0_list.append(rt)
        elif job.job_class == "1":
            t1_list.append(rt)

    if len(t0_list) == 0 or len(t1_list) == 0:
        return None

    mean_t0 = sum(t0_list) / len(t0_list)
    mean_t1 = sum(t1_list) / len(t1_list)
    weighted = 0.95 * mean_t0 + 0.052 * mean_t1

    return weighted, mean_t0, mean_t1


def mean_value(nums):
    return sum(nums) / len(nums)


def sample_sd(nums):
    if len(nums) <= 1:
        return 0.0

    avg = mean_value(nums)
    total = 0.0
    for x in nums:
        total += (x - avg) ** 2
    return math.sqrt(total / (len(nums) - 1))


def ci_95(nums):
    avg = mean_value(nums)
    sd = sample_sd(nums)

    if len(nums) <= 1:
        return avg, sd, avg, avg

    half = 1.96 * sd / math.sqrt(len(nums))
    return avg, sd, avg - half, avg + half


def main():
    # fixed parameters from the project
    n = 12
    tlimit = 2.5

    lam = 2.7
    a2l = 0.85
    a2u = 1.21

    p0 = 0.81

    alpha0 = 0.5
    beta0 = 4.7
    eta0 = 1.9

    alpha1 = 2.2
    eta1 = 2.4

    # you can change these later
    time_end = 50000.0
    replications = 80
    base_seed = 12345

    print(
        "n0    mean_weighted    sd          ci_low      ci_high     mean_T0     mean_T1"
    )

    all_answers = []

    for n0 in range(1, n):
        weighted_list = []
        t0_list = []
        t1_list = []

        for rep in range(replications):
            random.seed(base_seed + n0 * 1000 + rep)

            ans = run_one_time(
                n,
                n0,
                tlimit,
                time_end,
                lam,
                a2l,
                a2u,
                p0,
                alpha0,
                beta0,
                eta0,
                alpha1,
                eta1,
            )

            if ans is None:
                continue

            weighted, mean_t0, mean_t1 = ans
            weighted_list.append(weighted)
            t0_list.append(mean_t0)
            t1_list.append(mean_t1)

        if len(weighted_list) == 0:
            print(f"{n0:<5} no valid results")
            continue

        mean_w, sd_w, low_w, high_w = ci_95(weighted_list)
        mean_t0 = mean_value(t0_list)
        mean_t1 = mean_value(t1_list)

        all_answers.append((n0, mean_w, low_w, high_w))

        print(
            f"{n0:<5} "
            f"{mean_w:<16.6f} "
            f"{sd_w:<11.6f} "
            f"{low_w:<11.6f} "
            f"{high_w:<11.6f} "
            f"{mean_t0:<11.6f} "
            f"{mean_t1:<11.6f}"
        )

    print()

    if len(all_answers) > 0:
        best = all_answers[0]
        for item in all_answers:
            if item[1] < best[1]:
                best = item

        print("best result:")
        print(
            f"n0 = {best[0]}, mean = {best[1]:.6f}, "
            f"95% CI = [{best[2]:.6f}, {best[3]:.6f}]"
        )


if __name__ == "__main__":
    main()
