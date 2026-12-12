# Immediate price bootstrap and paired delay evaluation

The live-price workflow runs on a narrowly scoped main push to its collector
or context files, scheduled/manual runs, or a repository-owner issue with
exact title `[surge] refresh live prices`. No issue body is executed.
The issue event checks sender ID, owner ID, user type and issue author.
An existing issue is not a repeat trigger; do not spam issues. The scheduler
and owner issue both use the same main concurrency group. No geographic or
rate-limit bypass. A request is not proof of execution.

Same-run local context joins the captured ticker and pinned report; no new API
calls for the join. It can HOLD even when prices are fresh if the hourly model
is stale. GitHub artifacts still need provenance and read-time age validation.
The existing authenticated reader now accepts main push runs and owner issue
runs only after validating workflow identity and exact collector/workflow bytes.

The paired evaluator is an offline harness, not a fitted model. Input is
a list of market, decision_at, frozen_at, outcome_end, hit (true/false/null),
baseline_selected and policy_selected. Both selections must come from
the same frozen cohort and independent matured outcome ledger. No actual
dataset supplied, no recall improvement claimed. A real host still requires
owner-provided infrastructure; systemd template from #185 remains unchanged.
