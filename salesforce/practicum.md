# Live Salesforce implementation practicum

**Outcome** Configure, run, and troubleshoot Meridian Relay's revenue controls in a real isolated Salesforce training org. Allow two or three sessions. Completion requires actual org evidence and a second test persona with restricted permissions. The local fixtures are useful preparation.

## 1. Configure and seed the org

1. Create a fresh Trailhead Playground or dedicated Developer Edition. Record the org type, date and partially redacted org ID in your run sheet. Use the Salesforce CLI for the reproducible path. Authenticate with your training org credentials. Verify the alias points to the training org in the browser before imports. [Create a Trailhead Playground](https://trailhead.salesforce.com/content/learn/modules/trailhead_playground_management/create-a-trailhead-playground) · [Salesforce CLI web login](https://developer.salesforce.com/docs/platform/salesforce-cli-reference/guide/cli_reference_org_login_web.html)

   ```console
   sf org login web --alias meridian-relay-lab
   sf org open --target-org meridian-relay-lab
   ```

2. Run the [base configuration](README.md) for Account and Opportunity. Add Unique External ID Text `Lab_Opportunity_ID__c` to Opportunity. Add Rejected to the approval-status picklist. If the org exposes multiple sales processes, choose one and record the exact Proposal stage and Opportunity record type that your test users can use. Label Amount as ARR in your operating notes and reports. Use the feature's existing stage labels.
3. Bulk upsert the four Accounts and query their Salesforce IDs. Repeat the upsert and compare before/after IDs. Use the same org alias on every command. [Bulk upsert](https://developer.salesforce.com/docs/platform/salesforce-cli-reference/guide/cli_reference_data_upsert_bulk.html) · [SOQL via Salesforce CLI](https://developer.salesforce.com/docs/platform/salesforce-cli-reference/guide/cli_reference_data_query.html)

   ```console
   sf data upsert bulk --target-org meridian-relay-lab --sobject Account --external-id Lab_Account_ID__c --file salesforce/seed/accounts.csv --wait 5
   sf data query --target-org meridian-relay-lab --query "SELECT Id, Name, Lab_Account_ID__c FROM Account WHERE Lab_Account_ID__c IN ('A012','A013','A014','A016') ORDER BY Lab_Account_ID__c"
   ```

4. Copy [opportunities.csv](seed/opportunities.csv) to an ignored build location. Replace the `Lab_Account_Key` header with `AccountId` and replace each account key with its returned Salesforce ID. Add a `StageName` column with values valid for the chosen sales process. Put the four rows in the Proposal stage to start and use Draft on the approval field. If the org requires RecordTypeId or other fields, add the correct training values. Upsert Opportunity using `Lab_Opportunity_ID__c` and query the four results. Record the bulk job outcome and verify that repeated upsert preserves the Opportunity IDs.

## 2. Operate Deal Desk and hand off to customer success

1. Create an Opportunity validation rule using the controlled rollout in [lab 01](../labs/01-crm.md). Run a Proposal push with blank Next Step, supply the missing milestone and retry. Test an API or file edit as well as the UI.
2. Configure the [approval task Flow](README.md#automate-the-follow-up). Assign the rep read access and the approver edit access to Approval Status. As approver move O013 Draft → Pending, edit another field while Pending, and repeat the transition after Rejected. As rep try to edit the shared record's approval field. Demonstrate one separate test of record sharing. If your org cannot provision a second persona, move to a training org that can before claiming completion.
3. Create a custom object Lab Contract with deployment status Deployed, a text or auto-number record name, and Allow Reports enabled. Add a tab and grant the reviewer read access. Add a Lookup to Opportunity, Unique External ID Text `Origin_Key__c`, Date `Term_End__c`, Currency `Starting_ARR__c` and Picklist `Renewal_Status__c` with Pending, Renewed and Churned. Make the Opportunity lookup and Term End required. Use the end as the renewal-effective date in this case. Enter A012/O012, A013/O013, A014/O014, and A016/O016 as **simulated historical contract records**, using the locally derived annual amounts and anniversary dates. Capture starting ARR on these contracts rather than reading Opportunity Amount dynamically. Record who is accountable for the renewal decision and the renewal pipeline.
4. Make a working Deal Desk queue or report filtered to Pending Opportunities. Add a Lab Contract report filtered to 2026-07-01 through 2026-09-30, with Starting ARR summed by Renewal Status. Update only the case outcomes backed by signed evidence. For O016 create a separate linked expansion Opportunity on A016 for incremental ARR and leave starting contract ARR intact. Explain how the separate records keep the cohort and expansion pipeline reconcilable.

## 3. Inject and troubleshoot failures

| Inject | Evidence to deliver |
| --- | --- |
| Use a nonexistent account ID in a copy of one import row | Failed-row error, corrected input and successful targeted retry |
| Blank Next Step on Proposal | Validation error, valid input, and update succeeds through the same entry point |
| Add approval-field edit in a permission set assigned to the rep | Reproduce excess access, remove the grant, and demonstrate the denial on the shared record |
| Configure Flow to run any time a qualifying row is saved | Reproduce the extra task, restore the transition criteria, retest and document how you handled test duplicates |
| Change the O016 Opportunity Amount during the renewal exercise | Show independent starting contract ARR and explain which signed event supports the expansion |

Finish with an evidence pack containing before/after reports, job IDs, redacted query results, Flow version and debug results, test persona, recorded failures, repairs and rerun outcomes. Roll back only the intentionally introduced faults and note which test artifacts you retained. Do not include credentials or access tokens in any export. Compare with the [practicum solution](../solutions/12-salesforce.md).
