import sys
import random
from collections import deque

INF = float("inf")


class Job:
    def __init__(self, arrival_time, service_time, indicated_group):
        self.arrival_time = arrival_time
        self.service_time = service_time
        self.indicated_group = indicated_group  # 0 or 1

        # final classification in dep file: "0", "1", or "r0"
        self.classification = None
        self.departure_time = None

        # whether this job has ever been killed by a Group 0 server
        self.was_killed = False

    def response_time(self):
        return self.departure_time - self.arrival_time


class Server:
    def __init__(self, group_id):
        self.group_id = group_id  # 0 or 1
        self.busy = False
        self.job = None
        self.next_departure_time = INF
        self.will_be_killed = False

    def assign_job(self, job, now, tlimit):
        self.busy = True
        self.job = job

        if self.group_id == 0:
            if job.service_time <= tlimit:
                self.next_departure_time = now + job.service_time
                self.will_be_killed = False
            else:
                self.next_departure_time = now + tlimit
                self.will_be_killed = True
        else:
            self.next_departure_time = now + job.service_time
            self.will_be_killed = False

    def clear(self):
        self.busy = False
        self.job = None
        self.next_departure_time = INF
        self.will_be_killed = False


def format4(x):
    return f"{x:.4f}"


def read_mode(test_id):
    filename = f"config/mode_{test_id}.txt"
    with open(filename, "r") as f:
        return f.read().strip()


def read_para(test_id, mode):
    filename = f"config/para_{test_id}.txt"
    with open(filename, "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    n = int(lines[0])
    n0 = int(lines[1])
    tlimit = float(lines[2])

    if mode == "random":
        time_end = float(lines[3])
        return n, n0, tlimit, time_end
    else:
        return n, n0, tlimit, None


def read_interarrival_trace(test_id):
    filename = f"config/interarrival_{test_id}.txt"
    vals = []
    with open(filename, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                vals.append(float(line))
    return vals


def read_service_trace(test_id):
    filename = f"config/service_{test_id}.txt"
    vals = []
    with open(filename, "r") as f:
        for line in f:
            line = line.strip()
            if line:
                parts = line.split()
                service_time = float(parts[0])
                group_id = int(parts[1])
                vals.append((service_time, group_id))
    return vals


def read_interarrival_random(test_id):
    filename = f"config/interarrival_{test_id}.txt"
    with open(filename, "r") as f:
        parts = f.read().strip().split()

    lam = float(parts[0])
    a2l = float(parts[1])
    a2u = float(parts[2])
    return lam, a2l, a2u


def read_service_random(test_id):
    filename = f"config/service_{test_id}.txt"
    with open(filename, "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    p0 = float(lines[0])

    second = lines[1].split()
    alpha0 = float(second[0])
    beta0 = float(second[1])
    eta0 = float(second[2])

    third = lines[2].split()
    alpha1 = float(third[0])
    eta1 = float(third[1])

    return p0, alpha0, beta0, eta0, alpha1, eta1


def generate_trace_jobs(test_id):
    interarrivals = read_interarrival_trace(test_id)
    services = read_service_trace(test_id)

    jobs = []
    arrival_time = 0.0

    for i in range(len(interarrivals)):
        arrival_time += interarrivals[i]
        service_time, group_id = services[i]
        jobs.append(Job(arrival_time, service_time, group_id))

    return jobs


def sample_group(p0):
    r = random.random()
    if r < p0:
        return 0
    return 1


def sample_group0_service(alpha0, beta0, eta0):
    # truncated Pareto-like distribution
    # F(t) = (alpha^{-eta} - t^{-eta}) / (alpha^{-eta} - beta^{-eta}), alpha < t < beta
    u = random.random()
    a = alpha0 ** (-eta0)
    b = beta0 ** (-eta0)
    value = a - u * (a - b)
    return value ** (-1.0 / eta0)


def sample_group1_service(alpha1, eta1):
    # Pareto-like distribution
    # F(t) = 1 - (alpha/t)^eta
    u = random.random()
    return alpha1 / ((1.0 - u) ** (1.0 / eta1))


def generate_random_interarrival(lam, a2l, a2u):
    a1 = random.expovariate(lam)
    a2 = random.uniform(a2l, a2u)
    return a1 * a2


def find_idle_server(servers, group_id):
    for server in servers:
        if server.group_id == group_id and not server.busy:
            return server
    return None


def try_send_to_idle_server(servers, group_id, job, now, tlimit):
    server = find_idle_server(servers, group_id)
    if server is None:
        return False

    server.assign_job(job, now, tlimit)
    return True


def move_queue_head_to_server(queue_obj, servers, group_id, now, tlimit):
    server = find_idle_server(servers, group_id)
    if server is None or not queue_obj:
        return False

    job = queue_obj.popleft()
    server.assign_job(job, now, tlimit)
    return True


def find_next_departure_server(servers):
    min_time = INF
    min_server = None

    for server in servers:
        if server.next_departure_time < min_time:
            min_time = server.next_departure_time
            min_server = server

    return min_server, min_time


def write_outputs(test_id, completed_jobs):
    completed_jobs.sort(key=lambda job: job.departure_time)

    dep_filename = f"output/dep_{test_id}.txt"
    with open(dep_filename, "w") as f:
        for job in completed_jobs:
            f.write(
                f"{format4(job.arrival_time)} "
                f"{format4(job.departure_time)} "
                f"{job.classification}\n"
            )

    group0_rts = []
    group1_rts = []

    for job in completed_jobs:
        rt = job.response_time()
        if job.classification == "0":
            group0_rts.append(rt)
        elif job.classification == "1":
            group1_rts.append(rt)
        # r0 is not included in either mean

    mrt0 = 0.0 if len(group0_rts) == 0 else sum(group0_rts) / len(group0_rts)
    mrt1 = 0.0 if len(group1_rts) == 0 else sum(group1_rts) / len(group1_rts)

    mrt_filename = f"output/mrt_{test_id}.txt"
    with open(mrt_filename, "w") as f:
        f.write(f"{format4(mrt0)} {format4(mrt1)}\n")


def process_departure(server, servers, q0, q1, clock, tlimit, completed_jobs):
    departing_group = server.group_id
    job = server.job
    killed = departing_group == 0 and server.will_be_killed

    server.clear()

    if killed:
        job.was_killed = True
        job.classification = "r0"

        # recirculate to Group 1
        if not try_send_to_idle_server(servers, 1, job, clock, tlimit):
            q1.append(job)
    else:
        if job.was_killed:
            job.classification = "r0"
        elif departing_group == 0:
            job.classification = "0"
        else:
            job.classification = "1"

        job.departure_time = clock
        completed_jobs.append(job)

    # after a departure from group i, same group pulls next job from queue i
    if departing_group == 0:
        move_queue_head_to_server(q0, servers, 0, clock, tlimit)
    else:
        move_queue_head_to_server(q1, servers, 1, clock, tlimit)


def simulate_trace(test_id, n, n0, tlimit):
    jobs = generate_trace_jobs(test_id)

    servers = []
    for _ in range(n0):
        servers.append(Server(0))
    for _ in range(n - n0):
        servers.append(Server(1))

    q0 = deque()
    q1 = deque()
    completed_jobs = []

    next_arrival_index = 0
    next_arrival_time = jobs[0].arrival_time if jobs else INF

    while True:
        dep_server, next_departure_time = find_next_departure_server(servers)

        if next_arrival_time == INF and next_departure_time == INF:
            break

        if next_arrival_time < next_departure_time:
            clock = next_arrival_time
            job = jobs[next_arrival_index]

            if not try_send_to_idle_server(
                servers, job.indicated_group, job, clock, tlimit
            ):
                if job.indicated_group == 0:
                    q0.append(job)
                else:
                    q1.append(job)

            next_arrival_index += 1
            if next_arrival_index < len(jobs):
                next_arrival_time = jobs[next_arrival_index].arrival_time
            else:
                next_arrival_time = INF
        else:
            clock = next_departure_time
            process_departure(
                dep_server, servers, q0, q1, clock, tlimit, completed_jobs
            )

    write_outputs(test_id, completed_jobs)


def simulate_random(test_id, n, n0, tlimit, time_end):
    lam, a2l, a2u = read_interarrival_random(test_id)
    p0, alpha0, beta0, eta0, alpha1, eta1 = read_service_random(test_id)

    servers = []
    for _ in range(n0):
        servers.append(Server(0))
    for _ in range(n - n0):
        servers.append(Server(1))

    q0 = deque()
    q1 = deque()
    completed_jobs = []

    next_arrival_time = generate_random_interarrival(lam, a2l, a2u)

    while True:
        dep_server, next_departure_time = find_next_departure_server(servers)
        next_event_time = min(next_arrival_time, next_departure_time)

        if next_event_time == INF or next_event_time > time_end:
            break

        if next_arrival_time < next_departure_time:
            clock = next_arrival_time

            group_id = sample_group(p0)
            if group_id == 0:
                service_time = sample_group0_service(alpha0, beta0, eta0)
            else:
                service_time = sample_group1_service(alpha1, eta1)

            job = Job(clock, service_time, group_id)

            if not try_send_to_idle_server(servers, group_id, job, clock, tlimit):
                if group_id == 0:
                    q0.append(job)
                else:
                    q1.append(job)

            next_arrival_time = clock + generate_random_interarrival(lam, a2l, a2u)
        else:
            clock = next_departure_time
            process_departure(
                dep_server, servers, q0, q1, clock, tlimit, completed_jobs
            )

    write_outputs(test_id, completed_jobs)


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 main.py <test_id>")
        return

    test_id = sys.argv[1]
    mode = read_mode(test_id)
    n, n0, tlimit, time_end = read_para(test_id, mode)

    if mode == "trace":
        simulate_trace(test_id, n, n0, tlimit)
    elif mode == "random":
        simulate_random(test_id, n, n0, tlimit, time_end)
    else:
        print("Invalid mode")


if __name__ == "__main__":
    main()
