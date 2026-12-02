# HA3 One-Page Image-Schema Annotation Guide (Emotion)

This guide makes our 20 Emotion expression annotations (`annotations.csv`) reproducible by an independent annotator. Every annotation must separate four analytical levels — **Expression**, **Concept**, **Frame**, and **ImageSchema** — and must record a **target**, **schema(s)**, **confidence**, **context span**, **bodily-pattern rationale**, and **provenance**.

---

## 1. The Seven Canonical Schemas (and Outside-Repertoire Policy)

| Schema | One-line operational definition |
| --- | --- |
| **CONTAINER** | A bounded region with an interior, boundary, and exterior that can enclose, fill, overflow, or be entered/exited. |
| **PATH** | A directed trajectory from a source along a route toward a goal, optionally encountering obstacles or landmarks. |
| **FORCE** | A physical interaction involving push, pull, weight, impact, blockage, or counterforce against resistance. |
| **BALANCE** | A symmetrical equilibrium maintained, restored, or tipped by competing weights or counterforces on a fulcrum. |
| **UP-DOWN** | Vertical spatial orientation used to structure quantity, intensity, status, or affective valence along a scale. |
| **LINK** | A physical bond, tie, or proximity connecting two entities that can hold, tighten, or be severed. |
| **PART-WHOLE** | A compositional relation in which constituent parts belong to and configure a larger whole. |

**Outside-repertoire policy:** If an expression is clearly grounded in a recurring bodily pattern not covered by the seven schemas above, do **not** force-fit it into `CONTAINER` or `FORCE`. Record the domain finding explicitly with `repertoire_status = outside_repertoire` (e.g., **TEMPERATURE** for *warmth toward the friends* in `EXP_15`).

---

## 2. Confidence Scale (1–3)

Confidence is assigned **separately to each schema label** on a 1–3 scale and must be justified by the `context_span`:

- **3 — Strong contextual warrant:** The expression and context span explicitly profile the schema's bodily relational slots (e.g., *bottled up inside* → interior + boundary → `CONTAINER (3)`).
- **2 — Plausible / context-sensitive:** The bodily pattern is recognizable, but the wording is partly lexicalized, borders on literal bodily sensation, or competes with another construal (e.g., *her anxiety mounting* → `UP-DOWN (2); FORCE (2)`).
- **1 — Speculative / backgrounded:** A secondary relational cue is weakly implied by a verb or frame but not foregrounded by the context span (e.g., *mood lifted* → secondary `FORCE (1)`).

---

## 3. Primary / Secondary Co-Activation Rule

Do **not** force a single label when two schemas operate simultaneously. Record a **secondary schema** (`co_activates_with`) whenever a second distinct bodily pattern is warranted by the same expression:

1. **Primary schema:** The relational pattern foregrounded by the main predicate and licensed by the `context_span`.
2. **Secondary schema:** A co-activated pattern that supplies an additional relational dimension (e.g., internal pressure inside a vessel, or a pulling force along a path).
3. **Separate confidences:** Always assign independent confidences to primary and secondary labels. A primary-3 + secondary-1 annotation is more informative than a single forced guess.

---

## 4. Two Worked Examples

- **Confidence-3 example (`EXP_01`, target: `emotion`):** *"She kept her emotions bottled up inside throughout the meeting."*
  - **Expression:** `kept her emotions bottled up inside` | **Context span:** `throughout the meeting`
  - **Schemas:** `CONTAINER (3); FORCE (2)`
  - **Rationale:** The body is construed as a sealed vessel enclosing emotions (`CONTAINER`, explicit interior/boundary → 3); maintaining composure during the meeting requires active restraint against outward pressure (`FORCE`, inferred counterforce → 2). Physical glass or liquid viscosity do not map.
- **Confidence-2 example (`EXP_17`, target: `freeze`):** *"A brief freeze in her movements followed a sudden surge of fear."*
  - **Expression:** `brief freeze in her movements` | **Context span:** `followed a sudden surge of fear`
  - **Schemas:** `FORCE (2); PATH (2)` | **Use type:** `literal`
  - **Rationale:** Sudden fear arrests ongoing locomotion (blockage counterforce `FORCE` interrupting a motor trajectory `PATH`). Both labels are confidence 2 because `freeze` denotes a literal bodily pause rather than a purely figurative construal, and the preposition `in` is non-spatial (not `CONTAINER`).

---

## 5. Reconciliation Rule

**Rule for `FORCE` vs. `PATH` and polysemous prepositions:** Never assign a schema from a surface keyword alone. When an expression contains a traversal verb (`overcame`) or preposition (`in`, `over`, `toward`), first ask **which relational slots the context span foregrounds**:
- If the context profiles **internal resistance subdued by effort** (*overcame his fear*), assign `FORCE` as primary and `PATH` as secondary; assign `PATH` as primary only when sequential stages or a route toward a goal are foregrounded (*back along a path of nostalgia*).
- If a preposition serves an idiomatic or non-spatial role (*in balance*, *in her movements*, *washed over*), ignore the surface preposition cue and annotate the underlying relational pattern.
