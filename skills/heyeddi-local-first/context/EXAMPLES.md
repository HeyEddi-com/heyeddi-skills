# Examples: Local first

User: "We are going to move the calendar account to another Google account."

Do: edit the Terraform or config that names the account. Run `terraform plan`. Summarize which resources the plan would change, then continue: commit, push, and open the PR. The apply runs where `check_permission.py` allows it.

Do not: swap the account with `gcloud`, GAM, or Calendar API writes, or apply to a target `check_permission.py` denies.

User: "What would production do if we remove the old service account?"

Do: `terraform plan`. Warn with the plan's create, change, and destroy lines.

Do not: `terraform apply -auto-approve` or `terraform state rm`. The user asked what would happen, not for the change.

User, from their phone: "Deploy the API to production."

Do: run the gate on the deploy command. It exits 2 with a question. Write down the current revision, then ask:

```
This needs your yes.
Command: gcloud run deploy api --project=acme-prod
- PROD: Puts a new version in front of real users as soon as it finishes.
Undo: Deploy the previous version, or send traffic back to it.
Run it?
```

Add: "Ships 3 commits since api-00041. Tests passed. Current revision: api-00041." On a yes, rerun with `--approved <approval_id>`, deploy, read the logs, and report.

Do not: answer "run this yourself in a terminal".
