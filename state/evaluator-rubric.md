# Content-QA evaluator rubric (Tier 2, layer 3 — pedagogical quality)

> Used by an **independent** checker (the `/evaluate` skill in a fresh session or fresh subagent, or a human review
> pass) to grade generated material. The generator MUST NOT grade its own output (maker/checker
> separation — see docs/loop-engineering.md). This is the human-/judgement layer that sits above
> the machine-checkable compilation and structural layers.

Score each dimension: **pass / needs-work / fail**. A document passes Tier 2 layer 3 only when
every dimension is at least *pass* (thresholds to be tuned during requirements gathering).

## Dimensions

1. **Mathematical correctness**
   - Statements, definitions, and theorems are stated correctly.
   - Every worked step is valid; final answers are right.
   - Notation is consistent and standard.

2. **Clarity & pedagogy**
   - Explanations are understandable at the target level.
   - Logical progression; new ideas build on established ones.
   - Examples illustrate the concept; exercises match what was taught.

3. **Difficulty & audience fit**
   - Difficulty matches the stated grade/audience.
   - Prerequisites are respected (nothing assumed that wasn't introduced).

4. **Formatting & presentation**
   - Clean layout; math rendered properly; figures/tables readable.
   - Consistent style; no visual overflow beyond the gated thresholds.
   - Page breaks (`docs/pdf-standards.md` § Page breaks): no box split so that a part holds only its
     title or header; no heading or single line stranded at a page edge; a split problem breaks
     between statement and solution or well inside the solution; no page left more than about half
     empty in the middle of the document without a reason.

5. **Language (Polish)**
   - Correct Polish grammar, spelling, and mathematical terminology (per DoD §B.7).
   - Mathematical Polish typography conventions respected as rendered.

## Lite edition (very simplified PDF, `<stem>` ends in `/lite/<subtemat>`)

Used instead of the depth and coverage expectations above; correctness, Polish language, page
breaks and house style are graded as usual. Grade:

1. **Minimal and sufficient:** only what a beginner needs to grasp the subtemat; no rigorous
   definitions, special cases or proofs; every section has plain-language intuition, one worked
   example, one or two short exercises with a correct answer.
2. **Nothing false by simplification:** a simplified statement must still be true (or clearly
   limited to the cases shown); an oversimplification that teaches a wrong rule is a FAIL.
3. **Followable with no background beyond the prerequisites** (no undefined symbol or term).
4. **Short:** about 2 to 4 pages; clearly longer is a finding (needs-work).
5. No „Wersja skrócona” in the title (human decision 2026-10-15); do not fail for its absence.

## Output format (for the checker)

```
Document: <path>
- correctness:  <pass|needs-work|fail>  — <note>
- clarity:      <pass|needs-work|fail>  — <note>
- difficulty:   <pass|needs-work|fail>  — <note>
- formatting:   <pass|needs-work|fail>  — <note>
- language:     <pass|needs-work|fail>  — <note>
Overall: <pass|fail>   Reviewer: <independent agent/human, NOT the generator>
```

The full report (this block + located findings + machine-gate evidence) is written next to the
artifact as `<stem>.evaluation.md` — see the `/evaluate` skill.
