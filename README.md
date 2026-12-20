# Sentinel Detection-as-Code

This repo contains Microsoft Sentinel as code. Detection rules are written as YAML files, checked by a Python validator, and deployed to Sentinel with Terraform through a GitHub Actions pipeline that signs in to Azure with OIDC (no stored secrets).

## Repository layout

| Directory / file | What it contains |
|---|---|
| `detections/` | One YAML file per Sentinel analytic rule: the KQL query, schedule, severity, MITRE tactics and entity mappings. Adding a rule means adding a file here. |
| `infra/` | Terraform for the platform: resource group, Log Analytics workspace, Sentinel onboarding, and the scheduled analytic rules. |
| `infra/rules.tf` | Reads every file in `detections/` and creates one Sentinel scheduled rule per file with `for_each`. No Terraform change is needed for a new rule. |
| `scripts/yml_validator.py` | Python validator: checks each rule parses, has the required keys, a valid severity and at least one tactic. Exits non-zero on failure so the PR check fails. |
| `requirements.txt` | Python dependencies for the validator (`pyyaml`). |
| `.github/workflows/deploy.yml` | Pipeline: Terraform format check, rule validation, then OIDC sign-in, `init`, `validate` and `plan`, with the plan posted to the PR. |

Terraform state is stored remotely in Azure Storage. The backend block is left empty in code (partial configuration): the pipeline supplies the storage details from repository secrets at `terraform init`, and local runs use an uncommitted `backend.hcl`.

## Detections

| Rule | What it detects | Tactic | Severity |
|---|---|---|---|
| `rg-delete.yml` | A resource group was deleted | Impact | Low |
| `nsg-rule-modified.yml` | An NSG rule allows inbound traffic from any source (`*`, `Internet`, `0.0.0.0/0`, `Any`) | Defense Evasion | Medium |

Both rules query the `AzureActivity` table, fed by the subscription's Activity log, and have been tested end to end: the event was generated, the rule fired, and the alert appeared in Sentinel.

## Pipeline flow

1. A pull request triggers the workflow.
2. `terraform fmt -check` and the Python validator run first. A bad rule file stops the pipeline here.
3. The plan job signs in to Azure with a GitHub OIDC token (federated credential, no client secret), initialises the remote state, validates, and runs `terraform plan`.
4. The plan is posted as a comment on the pull request for review.

## What this demonstrates

| Requirement | Evidence in this repo | Status |
|---|---|---|
| Build and manage CI/CD pipelines for security platforms | GitHub Actions workflow: format check, rule validation, OIDC sign-in, plan posted to the PR | ✅ |
| IaC to deploy and manage security infrastructure | Workspace, Sentinel onboarding and analytic rules in Terraform, with remote state in Azure Storage | ✅ |
| Microsoft Sentinel experience | Connected a data source, wrote and tested KQL, analytic rules, MITRE mapping, alerts raised end to end | ✅ (lab scale) |
| Detection as code | Rules as YAML; Terraform loops over the folder, so a new rule is a new file only | ✅ |
| Security log integration | Subscription Activity log routed to the workspace via a diagnostic setting | ✅ |
| Python scripting and automation | Rule validator run as a pipeline gate | ✅ |
| Scalable, repeatable, maintainable | Data-driven rules, remote state, OIDC, validation before deploy | ✅ |
| Engineering over manual processes | Portal click-ops replaced with code and a pipeline | ✅ |
