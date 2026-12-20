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
| `.github/workflows/deploy.yml` | Pipeline: format check, rule validation and Checkov scan, then OIDC sign-in, `init`, `validate` and `plan` (posted to the PR). On merge to `main`, applies the saved plan. |

Terraform state is stored remotely in Azure Storage. The backend block is left empty in code (partial configuration): the pipeline supplies the storage details from repository secrets at `terraform init`, and local runs use an uncommitted `backend.hcl`.

## Detections

| Rule | What it detects | Tactic | Severity |
|---|---|---|---|
| `rg-delete.yml` | A resource group was deleted | Impact | Low |
| `nsg-rule-modified.yml` | An NSG rule allows inbound traffic from any source (`*`, `Internet`, `0.0.0.0/0`, `Any`) | Defense Evasion | Medium |

Both rules query the `AzureActivity` table, fed by the subscription's Activity log, and have been tested end to end: the event was generated, the rule fired, and the alert appeared in Sentinel.

## Pipeline flow

1. A pull request triggers the workflow. `main` is protected, so every change must come through a pull request with passing checks.
2. Three gates run in parallel: `terraform fmt -check`, the Python rule validator, and a Checkov security scan of the Terraform. Any failure stops the pipeline.
3. The plan job signs in to Azure with a GitHub OIDC token (federated credential, no client secret), initialises the remote state, validates, and runs `terraform plan`, saving the plan to a file.
4. On a pull request, the plan is posted as a comment for review.
5. After merge to `main`, the same job applies the saved plan, so exactly what was planned is what gets deployed.

## Shift-left security

Security checks run on every pull request, before anything reaches Azure.

| Control | How it is implemented |
|---|---|
| IaC static analysis (SAST for Terraform) | Checkov scans `infra/` for misconfigurations on every PR and blocks the merge on failure. |
| Detection content validation | The Python validator rejects malformed rules (bad YAML, missing keys, invalid severity, no tactics) before deployment. |
| Code quality gates | `terraform fmt -check` and `terraform validate` run before the plan. |
| No long-lived credentials | GitHub OIDC with federated credentials scoped to this repo's pull requests, `main` branch and `production` environment, using immutable repo and owner IDs. No client secret exists. |
| Reviewed, predictable changes | Branch protection on `main`, plan posted to the PR, and the saved plan is applied after merge. |
| Fork PR isolation | Public-repo fork PRs receive no secrets or OIDC token, and deployment only runs on pushes to `main`. |
| Supply chain | Core GitHub Actions pinned to commit SHAs; Terraform provider pinned to an exact version. |
| Secret hygiene | State, plan files and local backend config are git-ignored; state lives in Azure Storage with Entra ID auth. |

## What this demonstrates

| Requirement | Evidence in this repo | Status |
|---|---|---|
| Build and manage CI/CD pipelines for security platforms | GitHub Actions workflow: format, validation and Checkov gates, OIDC sign-in, plan posted to the PR, saved-plan apply on merge | ✅ |
| IaC to deploy and manage security infrastructure | Workspace, Sentinel onboarding and analytic rules in Terraform, with remote state in Azure Storage | ✅ |
| Microsoft Sentinel experience | Connected a data source, wrote and tested KQL, analytic rules, MITRE mapping, alerts raised end to end | ✅ (lab scale) |
| Detection as code | Rules as YAML; Terraform loops over the folder, so a new rule is a new file only | ✅ |
| Security log integration | Subscription Activity log routed to the workspace via a diagnostic setting | ✅ |
| Python scripting and automation | Rule validator run as a pipeline gate | ✅ |
| Scalable, repeatable, maintainable | Data-driven rules, remote state, OIDC, validation before deploy | ✅ |
| Engineering over manual processes | Portal click-ops replaced with code and a pipeline | ✅ |
