# HA3 Image-Schema Annotation Guide

## 1. Seven schemas

| Schema | Bodily pattern |
| --- | --- |
| CONTAINER | An interior and exterior separated by a boundary. |
| PATH | Motion from a source along a route toward a goal. |
| FORCE | Push, pull, weight, impact, resistance, or blockage. |
| BALANCE | Equilibrium maintained or disturbed by competing forces. |
| UP-DOWN | Vertical orientation, including changes along an intensity scale. |
| LINK | A connection that can hold, tighten, or break. |
| PART-WHOLE | A constituent belongs to a larger whole. |

Use `outside_repertoire` for a supported pattern beyond these seven, such as TEMPERATURE for affectionate warmth.

## 2. Confidence

**3** means the wording explicitly supports the relevant bodily pattern. **2** means the pattern is plausible with some inference. **1** means support is tentative. Score each label separately. Record the expression, target, context span, bodily rationale, use type and provenance. Literal and figurative uses can earn the same score.

## 3. Primary and secondary

The primary schema explains the pattern foregrounded in context. Record a secondary schema when it adds a distinct supported relation. Keep the Expression, Concept, Frame and ImageSchema separate in the graph.

## 4. Worked examples

**EXP_01 · confidence 3.** In *kept her emotions bottled up inside* during a meeting, CONTAINER (3) follows from the explicit interior of the bottle image. The effort of restraint is inferred, supporting secondary FORCE (2).

**EXP_17 · confidence 2.** In *brief freeze in her movements* after a surge of fear, FORCE (2) is plausible as blockage because movement halts and the mechanism is implicit. PATH (1) is weaker because the route and destination are unspecified. The pause in movement is literal.

## 5. Reconciliation rule

Ask what relation the expression and context make salient. In *overcame his fear*, internal resistance supports FORCE. Promote PATH when the discourse foregrounds a route, stages or a goal. In *in balance*, the preposition introduces a condition, so the equilibrium supports BALANCE.
