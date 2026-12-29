# Generation outage after a frontend release

Fictional EDXSO incident · Friday · All times IST · Blameless review

## Executive summary

A manual frontend release sent production generation requests to http://localhost:8000/api. In a browser, localhost refers to the visitor's own device. Sign-ups continued while generation failed and credits were deducted. The old version was restored manually at 14:10. The incident record reports 312 failed generations and outstanding refunds at restoration. Restoring the build did not resolve the accounting issue.

## Timeline from the assignment

**10:05** A new frontend version is deployed manually on Friday morning.

**10:20** Sign-ups continue. Every Generate Video click fails. Credits are still deducted.

**12:40** The first customer complaint arrives via WhatsApp.

**13:30** A developer identifies the production frontend calling http://localhost:8000/api.

**14:10** The old version is restored manually. 312 generations failed. Credits have not yet been refunded.

## Impact and uncertainty

The interval from reported failure to rollback was 3 hours 50 minutes. It took 2 hours 20 minutes from reported failure to the first complaint, another 50 minutes to identify the bad endpoint and 40 minutes from diagnosis to restoration.

Users lost access to generation and saw credits deducted without output. Potential consequences include support volume, refund costs and lost trust. The number of unique customers, value of credits, revenue loss, specific deployment mechanism and exact time of full recovery are unknown. Multiple failures may belong to one account. Do not infer 312 distinct refunds.

---

# Analysis and recovery

## Root cause and contributing conditions

The deployed browser code selected a loopback address for the generation API. Requests could fail without ever reaching the production backend. A healthy sign-up path therefore gave an incomplete view of availability. The credit system allowed an unsuccessful journey to carry a charge. The timeline does not establish how those debits were made. Investigate separate calls, prepayment and reconciliation records before assigning a mechanism.

The manual release and manual restoration are confirmed. Missing build validation, incomplete tests or insufficient rollback automation are plausible contributing conditions to investigate. The case gives no details of approvals, existing monitors or individual decisions.

## Detection gap

The first reported signal was the complaint. Server error rates alone can miss failures when traffic never arrives. Run the released interface from a clean browser with a dedicated synthetic account. Assert the destination, acceptance, owner-visible result and ledger outcome. Alert on a failed journey, a missing monitor or a sustained fall in accepted jobs relative to clicks. Track sign-ups separately. Scope client diagnostics to build identifier, route, outcome and correlation ID with no token or product content.

## Recovery procedure proposed for future incidents

Pause promotion, record the bad asset digest and preserve deployment metadata. Temporarily disable charging or generation if debits can continue. Publish a status update. Restore a previously tested immutable frontend and invalidate stale entry documents. Verify both a fresh browser and a returning session. Confirm one completed output, one settled reservation and no duplicate debit after a replay. Check service queues and compare successful journeys against expected traffic before reopening.

The only confirmed recovery action in this incident was the manual restoration. Assign a separate recovery owner to outstanding credits. Give customers an update on reimbursement timing even after generation is available again.

---

# Credit repair and prevention

## Proposed reconciliation

Preserve a read-only export for 10:05–14:10 IST with a buffer for clock skew and delayed processing. Confirm the calendar date before converting to UTC. Start from debits and holds, then left join attempts by account, request or idempotency key and job ID. Correlate browser failure events, gateway logs, worker outcomes, stored outputs and support reports. Include orphan debits without server requests. Compare the result with 312 failures and investigate differences without forcing equality.

Separate delivered, still processing, failed, duplicate and uncertain cases. Release expired holds after checking late completion. For an actual erroneous debit, lock the account and original transaction. Insert a compensating entry keyed uniquely by original debit ID. Increase balance by the original amount only if insertion succeeds, in the same transaction. Preserve the original record. Replaying the batch must produce zero additional credits. Never refund a released hold twice. Send ambiguous matches for human review.

Finance should independently compare before and after totals, prior refunds and settled outputs. Run a small reviewed batch, then the remaining approved cases. Notify affected users privately, provide an appeal channel and close only after discrepancies are assigned and tracked.

## Proposed corrective actions

**P0 · Frontend owner** Use relative API paths. Reject loopback URLs and disallowed origins in compiled assets before promotion.

**P0 · Platform owner** Deploy immutable build digests through a reviewed pipeline. Hold rollout until a production-like browser smoke test passes.

**P0 · Payments owner** Require a successful job for settlement. Test concurrent retries, worker crashes, orphan debits and refund replay.

**P0 · SRE on call** Alert within five minutes on synthetic failure or a missing probe. Rehearse browser-only failure quarterly.

**P1 · Release engineering** Keep the last known good digest and rehearse rollback with cached and fresh browsers. Record recovery time.

**P1 · QA lead** Test login and generation independently, including negative URL configuration and failed-generation accounting.

**P1 · Support lead** Publish a credit escalation path and reconcile open cases with finance daily during recovery.
