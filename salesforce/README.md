# Salesforce training-org procedure

Use a Salesforce training org in which you can administer metadata and create sample records. Setup labels and available user licenses vary. All core Python commands work with the repository fixtures.

Use this base setup as the first configuration checkpoint in the [live implementation practicum](practicum.md), which adds repeatable imports, contracts, reports and troubleshooting.

## Configure the objects

1. In Setup → Object Manager → Account → Fields & Relationships, create a Text field labeled Lab Account ID with API name `Lab_Account_ID__c`. Set it as External ID and Unique. In Object Manager → Opportunity, confirm that Stage, Close Date, Amount and Next Step are available to your training user.
2. Add `Lab_Approval_Status__c` as a restricted Opportunity picklist with values Draft, Pending and Approved. Add it to the layout. Explain how you would limit its edit permission to the approver persona.
3. Select a training opportunity stage named Proposal/Price Quote. If your org uses different stage labels, substitute the exact label in the formula and test matrix. Add an Opportunity validation rule called `Require_Proposal_Next_Step` with this formula, and set the error location to Next Step.

```text
AND(
  ISPICKVAL(StageName, "Proposal/Price Quote"),
  LEN(TRIM(NextStep)) = 0
)
```

4. Use two training users where licenses allow. Assign a permission set granting edit access to the approval picklist only to the approver. Ensure the rep's profile and other permissions do not grant approval-field edit access. In a dedicated training org, try private Opportunity sharing and assign the users to different hierarchy branches. Test field editability on a record visible to both, then verify record visibility separately on an unshared record.

## Load and verify

Create or upsert an Account using `A001` and `A002` from [accounts.csv](../data/accounts.csv). Map CSV `account_id` to the custom external ID and `name` to Name. In Data Import Wizard, select Accounts and Contacts and test Add New and Update Existing Records using the custom external ID as the Account match field, if offered in your org. An API upsert to `/services/data/vXX.X/sobjects/Account/Lab_Account_ID__c/A001` with a JSON Name value is an alternative. Choose the API version supported by your training org.

Create an Opportunity on one of the accounts and run the matrix. Retain only sample IDs and results in any public write-up.

| Case | Expected |
| --- | --- |
| Discovery or equivalent with blank Next Step | Saves |
| Proposal with blank or whitespace-only Next Step | Fails validation |
| Proposal with a meaningful Next Step | Saves |
| Re-import matching Lab Account ID with changed Name | Existing Id has new Name and row count stays constant |
| Rep edits approval-status field | Field write is denied |
| Approver edits approval-status field on a visible record | Field write succeeds |
| Rep opens a private unshared record outside hierarchy access | Record access is denied |

## Automate the follow-up

Create an after-save Opportunity record-triggered Flow, optimized for Actions and Related Records. Trigger when a record is created or updated and meets both conditions: Stage is your proposal stage and Lab Approval Status is Pending. For updates select only when the record changes to meet the conditions. Create a Task with WhatId set to the triggering Opportunity Id, OwnerId set to its owner, Subject set to Review proposal approval, and use values supported by your org for Status and Priority. Debug it before activation. Move Draft to Pending and expect one Task. Edit the Amount while Pending and expect no new Task. Return to Draft and enter Pending again to start a new review cycle. For production, use an approval-request ID when repeat cycles must be audited independently.

## Query and replay

Run [accounts.soql](accounts.soql) through your org's SOQL query tool. For an API-based export, URL-encode the query, send an authenticated GET, and follow the returned query locator until `done` is true. Run `python -m revops api` to practice the pagination contract over two local fixture pages. [Salesforce REST Query reference](https://developer.salesforce.com/docs/platform/api-rest/guide/resources-query) · [Execute a SOQL query](https://developer.salesforce.com/docs/platform/api-rest/guide/dome-query.html)
