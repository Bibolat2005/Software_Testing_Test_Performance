# SIS 4 — Simple Performance Test

## 1. Goal

For this assignment, I tested how a small local HTTP server behaves as more users send requests at the same time. I used the server from the Week 12 practice and changed one endpoint: `/items/42` now takes 100 ms to process instead of 50 ms. The server still allows only five requests to be processed at once.

The test ran only on my computer (`127.0.0.1`), not on a public website.

## 2. Test setup and user behavior

I used Locust to simulate two actions:

- `GET /items` — 70% of requests, with 50 ms of simulated processing time.
- `GET /items/42` — 30% of requests, with 100 ms of simulated processing time.

I chose this 70/30 split as a simple assumption, since I do not have real usage data. Each virtual user waits between 0.5 and 1.5 seconds before the next request.

I ran four separate tests with 20, 80, 150, and 200 users. Each test lasted 30 seconds, and the spawn rate was 25 users per second. Locust and the target server ran on the same computer.

**Environment:** Windows 11; AMD64 processor (12 logical CPUs); Python 3.14.7; Locust 2.47.0. The server has five workers, two fixed endpoints, no database, and small JSON responses (under 100 bytes).

**Test date:** December 2, 2026 (local time).

## 3. Performance requirement

My requirement was that, with **20 concurrent users** running this workload for **30 seconds** on the local machine, the overall **p95 should be below 250 ms**, **p99 below 400 ms**, and the **error rate below 1%**. This applies to the two endpoints described above, with no database and only two fixed request paths.

## 4. Prediction before running the tests

The average simulated processing time is:

`0.7 × 0.05 + 0.3 × 0.10 = 0.065 seconds`

With five workers, the theoretical maximum throughput is:

`5 / 0.065 ≈ 76.9 requests/second`

At low load, one user should send approximately:

`1 / (1 + 0.065) ≈ 0.94 requests/second`

So I expected the server to approach its limit at around:

`76.9 / 0.94 ≈ 82 users`

I expected response times to rise once the server reached that limit, even if the number of requests per second stopped increasing.

## 5. Results

The table uses the **Aggregated** row from the Locust CSV file for each test. The values are rounded for readability; I did not average percentiles between endpoints or between runs.

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
|---:|---:|---:|---:|---:|---:|
| 20 | 18.93 | 54 | 110 | 220 | 0.00% |
| 80 | 69.36 | 110 | 220 | 320 | 0.00% |
| 150 | 73.00 | 960 | 1100 | 1200 | 0.00% |
| 200 | 72.33 | 1600 | 1800 | 1900 | 0.00% |

## 6. What the results show

At **20 users**, the server met my requirement. The p95 was 110 ms, the p99 was 220 ms, and there were no reported errors.

At **80 users**, throughput increased to about 69 requests/second. This is already fairly close to the theoretical limit of 76.9 requests/second, and p95 was still 220 ms.

Increasing the load from **80 to 150 users** only raised throughput from 69.36 to 73.00 requests/second, but p95 increased from 220 to 1100 ms. With **200 users**, throughput actually dropped a little, while p95 reached 1800 ms. That tells me the server was overloaded: extra users mostly spent more time waiting instead of getting more work done.

Based on these four test levels, the **knee is around 80 users**, or more carefully, somewhere between 80 and 150 users. I cannot locate it more precisely without testing additional levels in that range.

The measured peak was about **73.00 requests/second**, compared with my prediction of **76.9 requests/second**. That is about **5% lower** than the theoretical value. The simple calculation ignores HTTP handling, Python thread scheduling, other work on the computer, and the fact that Locust and the server share the same machine. These are possible reasons for the difference; I did not separately measure each one.

## 7. Conclusion

The server handles 20 concurrent users comfortably under my chosen requirement. It gets close to its capacity around 80 users. After that point, sending more users does not noticeably improve throughput, but response times become much worse.

If I were testing a real application, I would first measure how long requests spend waiting for a free worker. I would also try intermediate loads (for example, 90, 100, and 120 users) and run Locust on a separate machine to get a clearer estimate of the server's limit.

## AI-use note

I used ChatGPT to help prepare the initial Python server changes, Locust test script, automation script. I ran the tests locally and reviewed the CSV results and final explanation. My prompt was:
**Question**
"I ran the performance tests and got these results. Do the numbers look reasonable, or could there be something wrong with my test setup?"

**Output of AI:**
Your results look reasonable based on how the server is configured.

At 20 users, the server handles around 18.93 requests per second with a p95 response time of 110 ms. At 80 users, throughput increases to 69.36 requests per second, which is close to the predicted maximum of 76.9.

However, at 150 and 200 users, throughput stays around 72–73 requests per second while response times increase significantly. This suggests that the server has reached its processing limit.

The results are consistent with the expected behavior. I don't see an obvious configuration problem from these numbers, but I would recommend repeating the tests with longer durations to confirm that the results are stable.

**Question**
"Why does the response time increase so much when I add more users, while the number of requests per second stays almost the same?"
**Output of AI:**
This happens because the server has a limited number of workers.

Your server can process only five requests at the same time. When more users send requests, the available workers become busy, and new requests have to wait.

At 80 users, the server processes about 69 requests per second, with a p95 response time of 220 ms.

At 200 users, throughput is still around 72 requests per second, but p95 increases to 1800 ms.

This means that adding more users doesn't make the server process more requests. Instead, it creates a longer queue.

This is a typical sign of server saturation, also called the performance knee.

**Question**
"Can you check my performance report and suggest what I could improve in the analysis and conclusion?"
**Output of AI:**
Your report covers the main requirements, including the workload model, performance requirement, prediction, test environment, and results.

I would suggest three improvements:

1. Clearly identify the performance knee. Based on your measurements, saturation appears to occur around 80–150 concurrent users. You could mention that a smaller test interval would help locate it more precisely.

2. Compare the theoretical and measured throughput. You predicted 76.9 requests per second, while the highest measured throughput was approximately 73 requests per second. The difference is about 5%, which could be explained by HTTP overhead, thread scheduling, and running Locust on the same machine.

3. Make the conclusion more specific. Mention that the server meets the performance requirement at 20 users, since p95 is 110 ms, p99 is 220 ms, and the error rate is 0%.

For future testing, I would recommend measuring queue waiting time and running longer tests to get more reliable results.

I used ChatGPT to review the testing approach, better understand the performance metrics, and get suggestions for improving the report. The tests were executed locally, and the results were checked using the Locust CSV files.
