# 01 Salesforce administration and release management

**Outcome** Configure and demonstrate an opportunity control, then decide whether it is ready for release. Use [case A](../cases/quarter-close.md#a-salesforce-release-incident--september-8) for the incident and the [training-org procedure](../salesforce/README.md) for setup. Allow 90 minutes, plus org setup.

## 1. Map the lifecycle

Draw Lead, Account, Contact, Opportunity and Opportunity Contact Role. Walk one converted lead through qualification and a later expansion. Distinguish company ownership, deal ownership and the buying contact. For Discovery through Closed Won and Closed Lost, name a buyer milestone or outcome that makes each stage credible.

## 2. Build and diagnose

In the training org, configure the custom external ID and approval picklist. Compare a page layout, field permissions and record sharing using the rep and approver personas. Keep object and record access constant when testing the field. Test the same record through the UI and API where your org supports both. Repeat the upsert and record the before and after IDs and counts.

Implement the strict Proposal validation rule in the training-org guide first. Reproduce the legacy-record failure. Design a transition-scoped version and test entry with a blank next step, clearing a populated next step while still in Proposal, and a permitted unrelated edit. Decide whether to clear the backlog before tightening the rule or to use a staged rollout with a monitoring report.

## 3. Defend the release

Configure the task Flow and test first entry into Pending, an unrelated update, and a second entry after rejection. Explain what a task owner should do when the approval is already closed. Provide a release sheet with persona, channel, record state, result and evidence for at least six cases. Include an API identity, bulk or repeat input, an approved backout owner, and one signal that would trigger backout. For offline study, label every check **Designed** until it has run in an org.

**Interview prompt** A user says the field is safe because it is hidden from their layout. How would you prove or disprove that assertion, and what would you change first?

After submitting the design, review the [Salesforce solution](../solutions/01-salesforce.md).
