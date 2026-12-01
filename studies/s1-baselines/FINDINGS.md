## Verdict

We asked whether corrected Principal Gradient Importance (PGI) chooses better filters to keep than simple scores, when every method gets the same budget, the same rule for splitting it between layers, and the same recovery. It does not. PGI beats random choice when little is retrained, but it loses to the best simple score at every budget. Once the whole network is fine-tuned, the choice of filters barely matters at all.

This criterion was written after the closed-form results were in, so the verdict is post hoc. The pre-registered test of the same question is [r0-go-no-go](../r0-go-no-go/), and it also says no.

## Evidence

All numbers are changes in validation accuracy against the unpruned network, averaged over three separately trained Conv2Net networks (seeds 42, 43 and 44), at 75.8% of parameters removed unless stated.

- **Final layer refitted (T1r), the headline level.** Taylor importance −8.35, corrected PGI −10.65 and random choice −11.39. PGI ranks eighth of twelve. Over the five budgets from 50% to 90% it ranks between fourth and ninth, and it never beats the best simple score.
- **Final layer fine-tuned with gradients (T1fc, T1g).** This changes almost nothing compared with refitting it in closed form. PGI scores −10.45 against −8.48 for batch-norm scale and −11.62 for random filters.
- **Whole network fine-tuned (T4).** Every method recovers five to seven points. The smallest weights (L1) reach −3.54, close to the paper's −3.78, while PGI scores −4.37 and random filters −4.26. All twelve methods fall within 1.8 points of each other. That is less than the 2.5-point spread between the three networks within a single method.
- **The selector matters less as retraining grows.** The gap between the best and the worst method at 75.8% shrinks from 4.2 points with the final layer refitted to 1.8 points with the whole network fine-tuned. At 90% it shrinks from 8.5 to 3.0 points.
- **Reproduction check.** On the paper's protocol, PGI at the paper's operating point (19 and 16 filters kept) with the final layer fine-tuned scores −10.47 on test data. Our earlier from-scratch code gave −10.50.

## Why we think this happened

PGI ranks filters by how they line up with the contrast between correct and incorrect outputs. That signal is computed from the outputs of a network that is about to be cut, and it says little about which filters the remaining network can do without. The simple scores measure how much a filter contributes now, which is closer to what pruning removes. With full fine-tuning, the network has enough capacity and training to rebuild what was lost, so the starting choice fades out.

## Limits

- Only Conv2Net on CIFAR-10, a small network in which 89% of the parameters sit in the final layer.
- Three trained networks, so differences under about one point cannot be told apart.
- The paper's −3.78 is approached only with whole-network fine-tuning, and there a simple score gets closer than PGI does.

## What this means for the project

PGI will not be the core selection score of our continual learning methods. In W3 and W4, the score that picks which units each task keeps becomes a pluggable choice, with L1, Taylor importance and PGI compared side by side. Because retraining hides the choice of filters, our continual learning experiments must report how much retraining each method uses.
