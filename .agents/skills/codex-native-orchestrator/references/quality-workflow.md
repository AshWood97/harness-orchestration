# Focused checking and completion

Start with the user's observable requirement. The host or reviewer traces the actual entry point to the consumer. For a read-only review, report what that trace establishes and any reachable defect. For implementation, the host owns the result across any split.

## Match the claim to the evidence

| Observation | What it establishes |
| --- | --- |
| Source shows a caller reaches a changed handler | That path is wired in the inspected code. Identify a remaining runtime dependency if it matters to the request. |
| An existing check ran the target input and asserted its consequence | The behavior covered by that input and assertion was exercised. A skipped case, empty selection or setup failure leaves that question open. |
| A status query returned successfully | The query worked. Read the state of the specified job to distinguish queued, running, successful and failed work. |
| Two branches passed their own checks | Their separate results are available. At integration, inspect the actual caller and producer together. Reuse a result that already exercised that combination. |

For example, a deployment lookup can exit 0 and return `in_progress`. Report the successful lookup and the pending deployment. If the same run later reports `completed` with conclusion `failure`, report the terminal failure and any reason the service actually returned. A different successful run answers a different question.

If an important claim remains open and execution is authorized, use the smallest existing observation that would distinguish the two outcomes. Examples include reopening the saved record through the normal reader, exercising the reported failing input, or querying the exact deployment. Use a reference implementation when one already exists and the disputed behavior is comparable. Additional tests need a concrete gap. Respect read-only, no-tests and scope limits.

## Resolve findings

A reviewer returns the trigger, reached location, requirement and observable consequence. If the necessary fact is missing, identify it precisely. The host supplies original requirements and source so reviewers of distinct questions can form independent judgments. A concern tied to another branch goes to its owner only when it affects the user's goal.

Use `finding_validator` when a specific finding is contested. First reconcile differences in input, version or caller. For `guardian` give the remaining question, why it matters to the requested result and the existing evidence to synthesize. It answers that question. The host decides overall completion. Ordinary delivery does not require either specialist.

During implementation, return a supported in-scope defect to the writer. Reuse existing passing checks on unaffected inputs and revisit the changed behavior and its direct consumers. Deliver the result and material limits once the request is satisfied. Do not attach a new test matrix, audit, sign-off, evidence file or digest as a routine final step. The skill's explicit-request-and-actual-consumer rule applies to hashing.
