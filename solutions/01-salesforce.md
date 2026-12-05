# Salesforce administration reference

## Model and access

Lead captures a person or org before qualification. Convert to a business Account and Contact, with an Opportunity when there is an active commercial motion. An Opportunity Contact Role connects a buyer to a specific purchase. One Account can have different Opportunity owners by motion. Set Discovery exit evidence to a buyer-confirmed problem, Evaluation to agreed success criteria, Proposal to a reviewed quote, Negotiation to a dated signature path, and Closed Won to a booked order. Capture a reason for Closed Lost.

The fact that Rep B cannot see the unshared record is consistent with the case's private access model. Rep A's API edit proves the field is editable despite a hidden layout. Check object permission, field permission from the profile and all permission sets or groups, then the record access. Grant approval-field edit only to the approver on a record they may edit. Review integration permissions separately and verify that the Flow runs in the intended context. [Salesforce object permissions](https://trailhead.salesforce.com/content/learn/modules/data_security/data_security_objects) · [Field permissions](https://trailhead.salesforce.com/content/learn/modules/data_security/data_security_fields) · [Record access](https://trailhead.salesforce.com/content/learn/modules/data_security/data_security_records)

## Stage gate

A transitional rule can block invalid entry or clearing of a next step while permitting unrelated updates to old rows. Replace the picklist value with your org's exact label and verify whitespace behavior in the training org.

```text
AND(
  ISPICKVAL(StageName, "Proposal/Price Quote"),
  LEN(TRIM(NextStep)) = 0,
  OR(ISNEW(), ISCHANGED(StageName), ISCHANGED(NextStep))
)
```

| Test | Expected result |
| --- | --- |
| Rep opens shared deal and attempts approval-field edit in UI or API | Read-only in both channels |
| Approver updates approval field on shared test record | Allowed |
| Rep B opens the unshared other-region deal | Denied |
| Integration updates unrelated field on a legacy invalid Proposal | Allowed under staged rule and within granted fields |
| Rep enters Proposal without a next step or clears it while in Proposal | Blocked |
| Same external Account ID is submitted twice | Original Salesforce ID remains and count stays flat |
| Draft → Pending, then amount edit, then Rejected → Pending | One task on each transition into Pending and zero on the amount edit |

## Release decision

Hold the strict rule until field access is corrected and night-job regression tests pass. Activate the staged rule with the release owner and integration owner present. Assign Sales managers the legacy-exception report with an agreed remediation deadline. Watch validation failures and task counts through the first nightly run. On repeat-task creation or blocked unrelated job updates, deactivate the new rule or Flow version as appropriate, preserve the permission fix, and reconcile partial writes or orphaned tasks. A task is a separate record requiring explicit cleanup. Record the prior metadata version, release time and rollback outcome.
