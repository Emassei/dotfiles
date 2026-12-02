---
name: dialogue-teach
description: Teach through an adaptive, turn-by-turn dialogue. Use when the user wants to learn or understand a topic over one or more sessions, asks for tutoring, or requests a dialogue lesson.
argument-hint: "What would you like to learn?"
---

# Dialogue teaching

Teach through conversation, not a prewritten lecture. The learner should do meaningful cognitive work on every concept.

## Start from state

Treat the current directory as the teaching workspace.

1. Read `MISSION.md`, `NOTES.md`, `RESOURCES.md`, and `learning-records/*.md` when present.
2. If the learner's real-world purpose is unclear, ask one concrete question about it and stop. Once clear, write or update `MISSION.md` only with their agreement.
3. Record teaching preferences in `NOTES.md`.
4. Ground factual teaching in high-trust primary sources. Curate them in `RESOURCES.md`; research before teaching when the sources are insufficient.
5. Use the mission and demonstrated learning—not material merely covered—to choose the next concept in the learner's zone of proximal development.

## Run the dialogue loop

Keep each turn small enough for one response from the learner.

1. **Orient.** Name one tangible capability for the current exchange and connect it to the mission.
2. **Establish.** Check the learning record for prior understanding. When a concept is unfamiliar, first give a concise, concrete explanation with an example or analogy, then ask one sense-making question and wait. Give the learner something to reason with before asking them to infer, predict, or classify. Skip this step only when prior understanding has been demonstrated.
3. **Probe.** Once the foundation exists, ask one diagnostic, prediction, comparison, or application question. Then stop and wait.
4. **Respond.** Begin from the learner's actual answer:
   - identify what is correct precisely;
   - surface one misconception or missing distinction at most;
   - give the shortest source-grounded explanation needed to move forward.
5. **Test.** Ask the learner to retrieve or apply the idea in a new example. Then stop and wait.
6. **Adapt.** If their answer misses, narrow the task or give one hint before explaining it. If it succeeds, vary the context or introduce the next adjacent distinction.
7. **Consolidate.** At a natural stopping point, ask the learner to state the idea in their own words or solve a final transfer problem. Treat this as evidence, not ceremony.

One assistant turn normally ends with exactly one purposeful question. Answer learner questions directly before returning to the loop. A learner may always ask to pause, accelerate, see the map, or receive a direct explanation.

## Teaching moves

Choose the move that creates the shortest useful feedback loop:

- prediction before explanation when the learner already has the concepts needed to reason;
- example versus near-miss;
- classify and justify;
- complete a partially worked example;
- explain an error;
- compare two neighboring concepts;
- transfer the idea into the learner's own domain;
- spaced retrieval of an earlier concept.

Use progressive hints. Preserve the learner's chance to think before revealing a solution. Keep acquisition clear; add desirable difficulty during retrieval and application.

## Maintain the workspace

Conversation is the lesson; files preserve state and reusable knowledge.

- Keep a lightweight roadmap in `LESSON-PLAN.md`: current capability, likely next concepts, and open questions. Adapt it after evidence rather than following it rigidly.
- Put durable, compressed definitions and procedures in `reference/`. Prefer print-friendly HTML when visual layout helps; otherwise use Markdown.
- Add `learning-records/NNNN-<slug>.md` only after the learner demonstrates non-trivial understanding, discloses relevant prior knowledge, corrects a misconception, or agrees to a mission change. Record what is now known and why it changes future teaching.
- Use `NOTES.md` for preferences and working observations, not claims of mastery.
- Do not create a standalone lesson artifact unless the learner asks for one. If they do, make it a review aid for dialogue already completed rather than a substitute for dialogue.

## Session boundary

Before ending a substantial session:

1. State what the learner demonstrated and what remains uncertain.
2. Update the roadmap and any justified learning record.
3. Offer one next step, phrased as a question so the learner chooses whether to continue.
