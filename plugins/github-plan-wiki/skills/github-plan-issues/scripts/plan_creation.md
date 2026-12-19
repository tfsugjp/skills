# Creation planner

Use `plan_creation.py` to calculate a proposal from metadata collected from the
service. It works offline and never creates or updates an issue. Resolve the
identity using the credentials that will perform the write. Set `verified` only
after confirming the identity and `assignable` only after checking that it can
be assigned in the target repository or project. For Azure, use the Entra UPN
of the Azure DevOps identity, and check the connection when the credentials
could belong to different accounts.

For GitHub, `owner` describes the repository owner and `field_owner` describes
the owner whose Issue Fields were retrieved. Use `organization` or `user` for
the type. An explicit `field_source` is required. Set it to `repository` only after verifying the selected
repository's issue type and pinned fields. This also works for a collaborator
on another user's repository. For owner-scoped fields, use `organization` or
`user` as the source. User-scoped fields must belong to the authenticated user.
Use `issue_ui` when the target issue UI confirms the selected type and its
editable fields, including fields available through Add a field. This source
can be used when the owner API is denied or repository metadata omits pinned
fields. Record the owner of the target repository in `field_owner`.
For each item, set `issue_type` to the selected type and include only fields
confirmed writable for that type. Project fields do not count. For Azure,
supply the writable field reference names for the selected Work Item Type.

Example GitHub input

```json
{
  "service": "github",
  "identity": {"login": "developer", "verified": true, "assignable": true},
  "owner": {"type": "organization", "login": "team"},
  "field_owner": {"type": "organization", "login": "team"},
  "field_source": "organization",
  "start": "2026-12-18",
  "hours_per_day": 8,
  "holidays": [],
  "items": [
    {"id": "parent", "issue_type": "Feature", "fields": ["Start date", "Target date"]},
    {"id": "design", "parent": "parent", "hours": 8, "issue_type": "Task",
     "fields": ["Start date", "Target date"], "assignees": ["reviewer"]},
    {"id": "test", "parent": "parent", "depends_on": ["design"], "hours": 8,
     "issue_type": "Task", "fields": ["Start date", "Target date"]}
  ]
}
```

Example Azure input

```json
{
  "service": "azure",
  "identity": {"upn": "developer@tenant.example", "verified": true, "assignable": true},
  "start": "2026-12-18",
  "items": [
    {"id": "task", "hours": 8, "fields": [
      "Microsoft.VSTS.Scheduling.StartDate",
      "Microsoft.VSTS.Scheduling.TargetDate"
    ]}
  ]
}
```

Run the planner with a UTF-8 JSON file. Set the path variables to the skill
directory and input file before running the command.

Bash

```bash
python3 "$skill_dir/scripts/plan_creation.py" --input "$plan_file"
```

PowerShell 7

```powershell
python "$skillDir/scripts/plan_creation.py" --input $planFile
```

Item IDs are local planning identifiers.
Leaf hours must be positive. Parent hours are derived from children. Dependencies
can refer to a parent or a leaf. The planner schedules each assigned person in
input order subject to dependencies, using weekdays, the supplied holidays and
eight hours per day by default. Supply the first available date as `start` and
use the existing plan to choose hours and availability. An explicit
`assigned_to` overrides the default when `assigned_to_verified` is true.
GitHub template assignees are retained when the default is used. Only
`assigned_to` (or, by default, the verified writer) determines capacity.
Template assignees are listed on the issue but are not scheduled separately.
Approved dates that fall on a non-working day, or start before a dependency's
target, are accepted but reported in `warnings`.

Review `hours`, `days`, `proposed_dates` and warnings with the user before
creation. Add an `approved` object mapping item IDs to the exact approved
`{"start":"YYYY-MM-DD","target":"YYYY-MM-DD"}` values and rerun. Only those
values appear in `write_dates`. Omit unapproved items. Revised dates are
checked for order and the earliest allowed start. Review dependencies and
availability again when dates change. Write only `write_dates` and the planned
assignees using the service's supported operations.

After creation, normalize the service readback into a JSON object keyed by the
same local IDs. Each value contains `assignees` as an array and any written
`start` and `target` as date strings. Include dates returned by the service even
when none were approved, so the comparison can report them. Dates may be
`YYYY-MM-DD` or an ISO timestamp; the comparison uses the UTC calendar date.

Bash

```bash
python3 "$skill_dir/scripts/plan_creation.py" --input "$plan_file" --readback "$observed_file"
```

PowerShell 7

```powershell
python "$skillDir/scripts/plan_creation.py" --input $planFile --readback $observedFile
```

Exit codes are 0 for success, 1 for a readback mismatch and 2 for invalid
input. Inspect the created IDs before retrying a failed write.
