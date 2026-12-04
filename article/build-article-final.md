# From Research to Simulation: Building an Adaptive Traffic Signal System for Istanbul

## TL;DR

Can adaptive traffic signals reduce waiting time under different traffic-demand patterns? I built a SUMO- and Python-based prototype that compares a Fixed-Time controller with a rule-based Adaptive controller under the same traffic demand. Across five matched seeds, Adaptive reduced mean waiting time by **18.64%** in balanced traffic and **31.89%** in north-south-heavy traffic; the earlier single-run values of **24.7%** and **35.7%** are reported as preliminary.

## Show-it: Reproducible simulation demo

The project includes a 3D replay viewer that shows the SUMO network, the Fixed-Time baseline, the Adaptive controller, comparison graphs, and the study limitations. The full demonstration is **4 minutes 39 seconds** long.

**Video:** [Adaptive vs Fixed Traffic Lights Results — Loom](https://www.loom.com/share/1f8becae7371405f88fef6f677afd633)

**Code, experiments, and 3D viewer:** https://github.com/kapoyrazkara-oss/istanbul-urban-mobility-digital-twin

## Research question

Can a simple, interpretable adaptive traffic-signal controller reduce vehicle waiting time compared with a fixed-time baseline under more than one traffic-demand pattern?

The goal is not to claim that this prototype is ready for deployment in Istanbul. The goal is to build a small, measurable pilot that exposes the design trade-offs before a real intersection is considered.

## What I built

The prototype uses Eclipse SUMO for microscopic traffic simulation and Python/TraCI for signal control. It contains a four-way signalised intersection for the original experiment and a larger 5×5 network for the digital-twin replay. The reproducible article experiment uses two route-demand patterns:

- **Balanced:** traffic is distributed across the approaches.
- **North-south-heavy:** the north-south approaches receive heavier demand.

For each scenario, the same demand seed is used for both controllers.

I define average waiting time as the mean `waitingTime` value reported by SUMO's `tripinfo` output, measured in seconds per completed vehicle. The same metric definition is used for the Fixed-Time and Adaptive runs.

## Controller design

The fixed-time baseline follows the signal program already defined in the SUMO network. The adaptive controller is rule-based and deliberately interpretable:

1. Measure stopped vehicles on the incoming approaches.
2. Compare the active approach queue with the opposing approach queue.
3. When the active direction has more pressure, extend the current green phase.
4. Keep the extension bounded so that no direction can hold the signal indefinitely.

The controller is not a machine-learning model. This is intentional: the first build is designed to make the cause of each decision visible and reproducible. The exact minimum/maximum phase values, extension step, and demand rates are documented in the repository and are not tuned after looking at the final result.

For the article experiment, the controller parameters and route-demand rates were:

| Parameter | Balanced | North-south-heavy |
|---|---:|---:|
| Minimum green duration | 24 s | 24 s |
| Maximum green duration | 42 s | 42 s |
| Maximum green extension | 18 s | 18 s |
| North-south flow period | 8 s | 5 s |
| East-west flow period | 14 s | 20 s |
| Demand window | 0–600 s | 0–600 s |

The Adaptive extension is calculated as `min(18, max(0, (active queue - opposing queue) × 2))`. The final phase duration is therefore bounded between 24 and 42 seconds for the reported experiment.

## The published work I am recreating

The closest research reference for this Build is **“A Simple Traffic Signal Control Using Queue Length Information”** by Gurcan Comert, Mecit Cetin, and Negash Begashaw [1]. Their paper describes a queue-length-based adaptive signal controller that adjusts the maximum green time from the measured queues on competing approaches. This is the main idea I am recreating in a smaller and more transparent prototype.

My controller is not an exact reproduction of their implementation. Their study uses VISSIM, cycle-by-cycle queue-length estimation, and parameter optimisation for the control formula. My version uses Eclipse SUMO, Python/TraCI, and a simple bounded rule: it compares the stopped-vehicle counts on the active and opposing approaches, then adds a limited green extension when the difference is positive. It does not use connected-vehicle estimation, a learned model, or offline parameter optimisation.

This distinction also matters when comparing my work with **SURTRAC**, the real-time adaptive signal system developed by Carnegie Mellon University [2]. SURTRAC coordinates decentralised intersections by communicating projected vehicle outflows to neighbouring signals. My current Build does not recreate that network-level coordination. It is a local, rule-based controller that provides a clear first step before testing coordinated control.

## Initial single-run result

The first article experiment produced the following results:

| Scenario | Fixed-time waiting | Adaptive waiting | Initial change |
|---|---:|---:|---:|
| Balanced | 12.97 s | 9.76 s | 24.7% lower |
| North-south-heavy | 15.62 s | 10.05 s | 35.7% lower |

These values came from one run per controller and scenario. They are therefore preliminary, not a general claim about all traffic conditions.

## Multi-seed validation

To test repeatability, I added a script that runs five matched seeds across both scenarios and both controllers. The paired design is important: for a given seed, the fixed-time and adaptive controllers see the same generated demand.

The aggregated table below is generated by `experiments/aggregate_results.py` after running `experiments/run_all.py`:

| Scenario | Controller | n | Mean waiting time | Standard deviation | Improvement |
|---|---|---:|---:|---:|---:|
| Balanced | Fixed-time | 5 | 12.93 ± 0.31 s | 0.31 s | — |
| Balanced | Adaptive | 5 | 10.52 ± 0.24 s | 0.24 s | 18.64% lower |
| North-south-heavy | Fixed-time | 5 | 14.74 ± 0.30 s | 0.30 s | — |
| North-south-heavy | Adaptive | 5 | 10.04 ± 0.47 s | 0.47 s | 31.89% lower |

The multi-seed results are lower than the initial single-run percentages, which is exactly why the validation step was necessary. The mean paired reduction in waiting time was 2.41 seconds in the balanced scenario, with a 95% confidence interval of 1.98 to 2.84 seconds. In the north-south-heavy scenario, the mean paired reduction was 4.70 seconds, with a 95% confidence interval of 4.00 to 5.40 seconds. These intervals are calculated from the five within-seed differences using a paired t-interval with four degrees of freedom.

Using the five matched seeds, adaptive control reduced mean waiting time by 18.64% in the balanced scenario and 31.89% in the north-south-heavy scenario. Because the sample contains only five seeds and one simulated intersection, these intervals support the observed direction of the effect but should not be treated as a city-wide estimate.

The reference paper reports improvements of 6% in average delay, 9% in stops, and 10% in queue length for random arrivals, and improvements of 3%, 3%, and 11% for platoon arrivals. These numbers are not directly comparable with my results because the paper uses VISSIM, a queue-length-based maximum-green formula, and different demand profiles, while my experiment uses SUMO, stopped-vehicle counts, and average waiting time on one synthetic intersection. The comparison is therefore useful for understanding the design relationship, not for ranking the two studies.

![Waiting time in each matched seed](../results/figures/multiseed-per-seed-waiting-time.png)

*Figure: Each vertical connector compares the Fixed-Time and Adaptive controllers under the same matched traffic demand.*

## What I learned

The first implementation made the controller easy to run, but the review showed that “it ran once” is not enough evidence. The main improvement is therefore not another visual feature; it is the experimental protocol: matched seeds, multiple repetitions, explicit parameters, and an aggregation script. The initial 24.7% and 35.7% results did not survive unchanged, but the direction of the effect did.

## Limitations

This is a rule-based prototype evaluated with five matched seeds on a single four-way intersection and a small, synthetic network. It does not use live Istanbul detector data, does not reproduce a geospatially exact Istanbul corridor, and does not model every safety, pedestrian, weather, or public-transport constraint. The results should be interpreted as a simulation finding under the stated assumptions, not as a prediction of city-wide impact.

## Next step

The next technical step is to compare the local controller with the coordinated controller in the 25-intersection digital-twin network, while preserving the same matched-seed evaluation protocol.

## References

[1]: https://arxiv.org/abs/2006.06337 "A Simple Traffic Signal Control Using Queue Length Information — Gurcan Comert, Mecit Cetin, and Negash Begashaw"
[2]: https://icll.ri.cmu.edu/projects/traffic/ "Surtrac: Scalable Urban Traffic Control — Carnegie Mellon University"
