# 01 CRM architecture and Salesforce administration

**Scenario** Sales wants stricter forecasting and a repeatable import. Reps need a clear next action, managers need an exception view, and the integration identity needs only the fields it exports.

**Objective** Design a four-object map and prove one stage gate, one idempotent import, and one access rule in a training org.

1. Diagram Lead conversion into Account and Contact, with an optional Opportunity. Add an Opportunity Contact Role for the buyer. Document the distinct ownership of an Account and Opportunity, and decide which team can edit each field in your proposal.
2. Define stage exit evidence. For Discovery require a confirmed problem and buyer contact, for Evaluation a success criterion, for Proposal a scoped quote, and for Negotiation a named procurement milestone. Define Closed Won evidence as an executed order and Closed Lost evidence as a coded loss reason.
3. Complete the [training-org procedure](../salesforce/README.md). Capture the validation-rule results, record counts after a repeat import, and the access matrix. Run the optional Flow or reproduce its filter in a report.
4. Explain where controls belong. Server-side validation protects edits from UI and integrations. A report can surface existing exceptions. Sharing controls access to rows, field permissions control field visibility and editability, and an automation user needs explicit access to run its job.

**Check** Show that an early-stage record saves with a blank Next Step, a Proposal does not, and the same Proposal saves after adding a next step. Demonstrate one real access difference between two user personas. Confirm that repeating an external-ID upsert changes one Account and creates zero duplicates. Include one reason to avoid blocking a quick opportunity creation with later-stage criteria.
