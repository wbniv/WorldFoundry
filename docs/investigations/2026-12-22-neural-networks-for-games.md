# Neural networks for games in World Foundry

2026‑12‑22 · Investigation · Proposed experiment, no training results yet

**Can a crab learn when to risk leaving shelter for food?** Put a morsel in the open. Let a predator pass between the crab and the food. A hungry crab might make a dash for it. A well-fed one might wait. Change only the crab’s energy and replay the encounter. If a player can see the decision change and explain why, we have the beginning of a useful game character.

[Try the interactive shoreline lab](2026-12-22-neural-networks-for-games/index.html) · Start at **80%**, select **Hungry · 15%**, then **Mirror shore**. Watch the winning action change from Wait to Right to Left. Select **Food in reach** to make feeding legal.

The lab evaluates a real forward pass with hand-set example weights. The two snapshots below show the same encounter with only energy changed. The drawing freezes time so you can inspect a choice before any movement changes the inputs.

<img src="2026-12-22-neural-networks-for-games/fed.png" width="700" alt="With 80% energy the crab waits. Wait scores 0.972 and Right scores 0.325.">

**Fed.** Waiting wins while the predator is near the food. Hide the predator at this energy and the crab moves toward the food.

<img src="2026-12-22-neural-networks-for-games/hungry.png" width="700" alt="At 15% energy the crab chooses to scuttle right toward the food.">

**Hungry.** The score for moving right stays at 0.325. What changes is the appeal of waiting. That distinction is easy to miss if we only watch the winning action.

This picks up a thread from Will’s neural-network work in the second half of the 1990s. The original games, training methods and surviving sources are still open questions. A deliberately small network gives us something we can inspect weight by weight, evolve on a modern machine and eventually try on vintage hardware.

## What we already have

The [earlier neural-forth investigation](2026-05-22-neural-forth.md) and [implementation plan](../plans/2026-05-22-neural-forth.md) describe a substantial starting point. The question now is whether a learned controller improves a game.

| Existing work | What it gives the experiment |
|---|---|
| [Neural layers](../../engine/neural-forth/nn.c) and [tensor operations](../../engine/neural-forth/tensor.h) | Dense layers, biases, activation functions, losses and an Adam optimizer. The current tensors contain 32-bit floats. |
| [Fuzzy NPC](../../engine/neural-forth/examples/mamdani-npc.fth) and [trainable behavior example](../../engine/neural-forth/examples/trainable-bt.fth) | A way to compare authored decisions with learned ones, or learn just one decision inside an authored behavior. |
| [Build configuration](../../CMakeLists.txt) and [standalone tests](../../engine/neural-forth/neural_forth_test.cc) | The zForth-dependent `WF_NEURAL_FORTH` option and a native `nf_test` target on supported builds. Rerun the tests before treating the module as a reference. |
| [Crabs](../plans/2026-12-21-crabs.md) and [shoreline tour](../plans/2026-12-21-crabs/shore-tour.html) | A place to inspect movement, with seven species and 18 animals in the first layout. Preserve the distinctive paddle strokes, planted feet and claw gestures. |
| [Haskell scripting investigation](2026-12-22-haskell-scripting.md) | A reason to separate the language used to describe and train a policy from the runtime shipped with a game. |

**Start with a separate, overhead shoreline simulation.** Give one crab high-level choices. Leave collisions, reach, legal movement, joint limits and animation timing to authored code. An action such as “feed” only succeeds when food is within reach. This makes it possible to swap brains while keeping the body and the world identical.

## A brain small enough to draw

Give the crab eight observations and four possible actions. A decision uses only information available to the animal. In the first experiment, sensors return normalized proximity in the range 0 to 1. Zero means absent, out of range or occluded. The closest visible object in each sector wins.

| Inputs | Meaning |
|---|---|
| 1–2 | Food to the left and right |
| 3–4 | Predator to the left and right |
| 5–6 | Shelter to the left and right |
| 7 | Remaining energy as a fraction of capacity |
| 8 | Food within feeding reach, either 0 or 1 |

The crab moves along a shoreline with a fixed left and right. This keeps the first experiment one-dimensional. In a later two-dimensional cove, add bearings and obstruction sensors and recalculate the parameter budget.

<img src="2026-12-22-neural-networks-for-games/network.png" width="700" alt="Eight sensors feed twelve hidden units and four action scores. Unit 11 connects energy to waiting and feeding.">

**Follow unit 11.** Its activation is `tanh(1 − 2 × energy)`. At 80% energy the activation is approximately −0.537. Multiplying by its weight of −0.75 adds 0.403 to Wait. At 15% it contributes about −0.453 instead. Unit 7 also carries energy into Wait. Select it with the arrows to see the other part of the change.

The thin lines show all possible connections, including zero weights. Highlighted paths show signed contributions at the current input. Read the numerical breakdown below the diagram to distinguish a zero input from a weak response. The scores are preferences, not probabilities.

For input vector x, compute the hidden response h and action scores q.

```text
h = tanh(W_1 x + b_1)
q = W_2 h + b_2
```

Choose the largest legal score. Mask feeding when nothing is in reach and movement beyond the shore. Resolve ties in a fixed order. Log raw scores and masked actions so the viewer can tell whether the network chose to wait or the world prevented a move.

In Haskell, the forward pass has the same shape as the mathematics. This sketch assumes dimension-checked layer operations. The rightmost function runs first.

```haskell
decide brain senses =
    chooseLegal senses
  . affine (outputLayer brain)
  . fmap tanh
  . affine (hiddenLayer brain)
  $ observe senses
```

Each decision is a pure function of the observations and the weights. There is no memory of a predator that just disappeared behind a rock. That limitation gives us a clean follow-up experiment. Hide the predator briefly and compare this controller with one given its last sighting or a small recurrent state.

### The 160-byte question

| Layer | Weights | Biases | Total |
|---|---:|---:|---:|
| Eight inputs to twelve hidden units | 96 | 12 | 108 |
| Twelve hidden units to four outputs | 48 | 4 | 52 |
| **Total** | **144** | **16** | **160** |

That is 144 multiply-accumulates per decision, plus biases, twelve nonlinear activations and action selection. At a proposed 10 decisions per second for 18 crabs, the arithmetic comes to **25,920 multiply-accumulates per second**. Sensing, animation and rendering are additional costs. Animals sharing a policy can share its weights.

| Parameter representation | Storage for one policy |
|---|---:|
| 32-bit floats throughout | 640 bytes |
| Signed 8-bit weights and 32-bit biases | 208 bytes |
| Signed 8-bit weights and biases | 160 bytes |

These are parameter counts. Budget separately for scales, accumulators, intermediate values, activation tables, program code and agent state. Eight-bit biases may lose useful precision. Test wider biases first.

## Teach the crab by breeding controllers

Start with fixed topology and mutate the numbers. This keeps each candidate the same size and makes every generation easy to compare. Training happens between runs. During play, the winning weights stay fixed.

<img src="2026-12-22-neural-networks-for-games/cycle.png" width="700" alt="Evaluate 64 brains on the same 16 encounters, keep four elites and mutate 60 copies. After 100 generations choose by validation and evaluate once on held-out shores.">

**Proposed first run.** Use 64 candidates, 16 encounters per candidate and 100 generations. That gives 102,400 training episodes per run. Keep four elites intact. Fill the remaining places by choosing an elite uniformly and perturbing each parameter independently with probability 0.1. Start with zero-mean Gaussian noise of standard deviation 0.1 and record it with the run. These are starting settings to revisit after seeing the first learning curves.

1. **Define the world.** Start on a short strip with shelter, finite food and a patrolling predator. Every tick consumes energy. Movement costs a little extra. A bite removes one morsel and restores energy. Contact outside shelter or starvation ends the episode. Set a time limit. Check that an authored crab can survive and that permanent hiding eventually fails.
2. **Keep encounters fair.** Precompute each food layout and predator patrol from a world seed. Give every candidate in a generation the same scenarios. Keep mutation randomness separate. Mirror each shore to expose a permanent preference for one direction.
3. **Measure behavior.** Start with the fraction of the episode survived plus the fraction of available food eaten, weighted equally. Also report both terms separately, deaths by cause, time sheltered and direction reversals. A crab that vibrates at a shelter boundary deserves inspection even if it scores well.
4. **Compare alternatives.** Run random legal actions, a hand-written rule, a fuzzy controller and the evolved policy on the same encounters. The simple rule flees nearby danger toward shelter, eats when safe and otherwise approaches food. Give every controller identical observations.
5. **Test generalization.** Use validation shores to select a checkpoint. Reserve a separate final set with unfamiliar patrol speeds and food placements. Repeat training with several independent seeds. Show paired differences and the worst replays alongside averages. Retain the authored controller if it plays better or is easier to tune for equivalent results.

### One replay worth keeping

Freeze the scene with a morsel two steps right, shelter one step left and danger approaching from the right. Run the same brain twice, once at 80% energy and again at 15%. Then mirror the scene. A useful review shows the four scores, the chosen action and what happened five decisions later.

If the crab always flees, remove the predator. If it still flees, inspect the observations and reward before enlarging the network. If a mirrored scene changes the outcome, check left/right sensor order and tie-breaking. These small interventions help distinguish a learned strategy from a bug.

## A laboratory for game designers

The first browser view should answer one question quickly. **Why did that creature do that?** Select an animal, pause on a decision, change one input and replay both outcomes. Keep the original run intact.

**What works in the mockup.** Change the energy slider, reflect the shoreline, hide the predator, bring food within reach or reset. Step through all twelve hidden units. The score bars show raw contributions to the decision, including a blocked feeding score. The comparison strip evaluates both energy presets against the same other inputs.

**What comes after training.** Add a timeline, checkpoint selection, a second replay and a fitness plot when we have recorded episodes. Until then the inspector makes no claim about learned behavior or survival.

**Browser check · 2026‑12‑22.** Chromium and WebKit reproduced the fed, hungry, mirrored, reachable-food and hidden-predator choices. Both passed the narrow-page overflow check at 390 px. On a phone, scroll the diagrams horizontally to retain legible labels.

In the replay view, show a selected neuron’s incoming contributions alongside its activation. Allow a designer to swap the champion and a parent into the same saved encounter. Compare learning curves across runs, adjust mutation settings for a new branch, and export a chosen checkpoint with enough information to reproduce it. A sensory change in the inspector tests the decision. A world change tests the resulting behavior over time.

## Where to take it in games

| Game-design question | Next experiment |
|---|---|
| Can enemies make less predictable tactical choices? | Learn the choice between pursuit, flanking and retreat. Keep attack warnings and cooldowns authored so the player can read them. |
| Can a racing opponent learn a driving style? | Record steering and throttle demonstrations, train by imitation and test recovery from starting positions the driver never visited. |
| Can a creature learn from delayed consequences? | Compare evolution with reinforcement learning on the same shoreline. Give both the same simulation budget and report training cost. |
| Can opponents improve against one another? | Use self-play and retain earlier opponents to reveal cycles where the newest strategy loses to an older one. |
| Can a creature move convincingly? | Start with intent and gait selection. Try learned motor control only after measuring foot sliding, joint limits and recovery from disturbances. |
| Can an aquarium sustain interesting behavior? | Add competing food seekers, then predators. Measure crowding, starvation and variety. Test whether cooperation actually occurs. |
| Can the game help a struggling player? | Estimate difficulty from recent attempts. Compare an optional hint with a simple authored trigger and preserve the player’s chosen difficulty. |
| Can we generate or test levels? | Generate candidate layouts, check hard constraints, then use agents with different abilities to find unreachable goals, exploits and dull routes. Keep human playtesting. |

## From a trained brain to a game

**Reference and training.** Use the shared Haskell container for a compact mathematical reference and deterministic experiments. Start with a CPU implementation. A TypeScript viewer can replay saved traces without retraining. Consider GPU batches only after profiling shows evaluation is the bottleneck.

**World Foundry.** Export layer dimensions, row-major weights, biases, sensor order and ranges, action order, activation, version and a small set of input/output examples. Compare a portable C evaluator and neural-forth against the same examples. Check how to load frozen parameters, release temporary tensor handles and share layers across actors. The current headers specify a global pool of 64 tensors and 16 layers. Eighteen separate two-layer controllers would exceed that layer budget. Verify lifetime and reuse before selecting an integration path.

**65816 experiment.** Train offline. Try signed integer arithmetic, widened accumulators, explicit rounding and saturation, and a lookup table for tanh. Compare scores and action disagreements, especially near ties. Run complete episodes again because one changed choice can alter every subsequent observation. Export C arrays or assembly data with the same test vectors. Measure the cost of multiplication, table lookup and memory access on the target before claiming the network fits a frame.

**Performance comparison.** Plot frames per second over time for authored, fuzzy and learned controllers. Use the same build, camera, population and replay windows. Keep the normal level defaults and switch the policy with a live level setting if supported. Report timing in scanline equivalents with the reference refresh rate and scanline count, clearly distinguished from physical scanout. Stagger decisions across frames and compare the effect on responsiveness.

## First useful deliverable

A repeatable shoreline encounter, four controllers, a frozen champion, two mirrored replays and a chart showing whether training helped on unfamiliar shores. Verify identical traces for repeated runs of the same build and seed. Check that the exported policy reproduces the reference decisions and that every illegal action stays blocked.

The most interesting outcome may be a single learned choice inside an otherwise scripted character. If the crab reliably finds food but takes an occasional understandable risk when hungry, a designer has something worth keeping.

This investigation proposes an external experiment. Any engine changes would need a separate proposal and explicit approval under the [project instructions](../../AGENTS.md).
