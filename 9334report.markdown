This project studies a multi-server system with a job isolation mechanism. The servers in the system are divided into two groups: Group 0 and Group 1. Group 0 is used to handle short jobs that users expect to complete within the time limit Tlimit, while Group 1 is used to handle ordinary jobs. If a job is submitted to Group 0 but cannot be completed within the Tlimit time, it will be killed and then resold to Group 1 for processing from the beginning. The project has two goals. First, implement the discrete event simulation program of this system. Second, under the fixed parameters given in the question, find the optimal n0, that is, the number of servers allocated to Group 0, to minimize the weighted mean response time.



1b. Verification of random number generation

In the random mode, my program needs to generate three types of random quantities: inter-arrival times, job group type, and service times. According to the requirements of the question, inter-arrival time is the product of an exponential random variable and a uniform random variable; The job group type is determined by the parameter p0; The service times of Group 0 and Group 1 come from two different distributions respectively. My program implements these random variables using random.expovariate(), random.uniform(), and inverse transform method.

To verify the rationality of this random number generation, I conducted three checks. First, generate a large number of group choices and observe whether the proportion of Group 0 is close to p0. Second, check whether the generation result of the inter-arrival time is always positive and the sample mean is stable. Third, check whether the service times meet the requirements of the distribution range. For example, the service time of Group 0 always falls within (alpha0, beta0), and the service time of Group 1 is always greater than alpha1. These inspection results indicate that the implementation of random distribution in random mode is correct.



