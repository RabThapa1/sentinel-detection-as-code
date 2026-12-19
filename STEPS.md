# Sentinel Detection-as-Code: Project Steps

Microsoft Sentinel detection rules stored as YAML, deployed with Terraform through a GitHub pipeline.

**MVP:** two detection rules stored as YAML, deployed to Sentinel by a GitHub pipeline that validates every pull request and deploys on merge.

**Progress:** 5 of 11 MVP steps done, step 6 nearly done. **Next:** add entity mappings, then step 7.

---

## Foundation

- [x] **1. Core infrastructure in Terraform:** resource group, Log Analytics workspace, Sentinel onboarding.
- [x] **2. Data source connected:** the subscription's Activity log (Administrative and Security) goes to the workspace.
  - [ ] Optional: bring the diagnostic setting into Terraform (it was created in the portal).
- [x] **3. Data confirmed:** a test resource group deletion showed up in `AzureActivity`.

## First detections

- [x] **4. KQL written and tested in the portal**
  - [x] Resource group deletion query
  - [x] NSG inbound "allow from anywhere" query (parses `Properties_d.responseBody`)
  - [ ] Precision test: an open rule matches, a rule allowing only my IP does not
  - [ ] Optional: remove duplicates with `summarize arg_max(TimeGenerated, *) by CorrelationId`
- [x] **5. Deploy the rules from YAML**
  - [x] `detections/rg-delete.yml`
  - [x] `detections/nsg-rule-modified.yml`
  - [x] `rules.tf` loops over the folder with `for_each`
  - [x] Fixed the `azrurerm` typo that broke `terraform init`
  - [x] Remove the leading space from the NSG file name
  - [x] Fix `enabld` to `enabled` in the NSG file
  - [x] NSG tactic: `DefenseEvasion` only (drop `Execution`)
  - [ ] Add the `dynamic "entity_mapping"` block in `rules.tf` (not done: incidents will have no entities)
  - [x] `terraform plan -out=tfplan`, then `terraform apply tfplan`
  - [x] Hit the rename/for_each key clash, diagnosed it from the state backup, renamed the rule to `nsg-rule-modified-2`
  - [ ] Both rules visible in Sentinel, under Analytics, Active rules
- [ ] **6. Prove it fires end to end**
  - [x] Create and delete a test resource group
  - [x] Add an inbound "Allow from Any" rule to a test NSG
  - [x] Both alerts fired in Defender/Sentinel: `nsg rule modified 2` (Medium, Defense Evasion) and `Resource Group Deleted` (Low, Impact), 2026-12-19
  - [ ] Add the `entity_mapping` block, re-trigger, and confirm the account and IP entities appear

> Do not start CI/CD until step 6 is ticked.

## Pipeline

- [ ] **7. Remote state and auth**
  - [x] Storage account for state created
  - [x] Move state to an Azure storage account (remote backend) with partial backend config (`backend "azurerm" {}` + `-backend-config`): migrated, plan shows no changes
  - [ ] Delete local `terraform.tfstate`, `.backup` and `tfplan`
  - [x] App registration (SPN) created
  - [ ] Federated credentials: `pull_request` and `environment:production`
  - [x] GitHub variables: client, tenant, subscription IDs, state RG and storage account
  - [ ] Make the variables available to the PR job (repository variables, not only environment variables)
  - [x] Roles: SPN is Owner for now; me and SPN have Storage Blob Data Contributor on the state storage
  - [ ] Cut the SPN down from Owner to least privilege before the demo
  - [x] `.gitignore` for `*.tfstate*`, `.terraform/`, `*.tfplan` and secret tfvars
  - [ ] Also ignore a plan file named `tfplan` (no extension), or save plans as `*.tfplan`
  - [ ] Push to GitHub
- [ ] **8. Python validator** (write it yourself): required fields, valid severity, at least one tactic, frequency matches period, no unknown keys. Exits non-zero on failure.
- [ ] **9. Pull-request workflow (CI):** fmt, validate, Checkov, validator, plan. Branch protection on `main`.
  - [ ] Move `.workflows/` to `.github/workflows/`
- [ ] **10. Deploy workflow (CD):** on merge to main, plan with `-out`, approval via a GitHub environment, apply the saved plan.
  - [ ] Rules take the workspace ID from the onboarding resource (needed for a fresh deploy)
  - [ ] `locals` decode each file once, keyed by rule `name`
- [ ] **11. Prove it through the pipeline:** change a severity or add a rule (for example, Key Vault deletion) purely through a pull request.

## Optional extras

- [ ] **12. NRT rule:** diagnostic setting deletion (T1562.008), with a `kind` field in the schema
- [ ] **13. SOAR playbook with AI:** Logic App that summarises the incident with a Foundry model and adds a comment
- [ ] **14. Custom log ingestion:** a Python script sends an API's events through the Logs Ingestion API, with the DCR in Terraform

## Wrap-up

- [ ] **15. README:** architecture, how to add a detection, the pipeline flow, known limitations
  - The NSG query checks only `sourceAddressPrefix`, not the plural `sourceAddressPrefixes`
  - NSG rules defined inside the NSG resource may log as an NSG write
  - Ingestion delay versus lookback window
  - Some Sentinel content needs azapi or ARM
- [ ] Practise the two-minute interview story, and explaining every decision in your own words
- [ ] **16. `terraform destroy`, and check the bill**
