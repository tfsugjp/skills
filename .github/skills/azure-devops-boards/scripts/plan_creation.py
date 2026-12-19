#!/usr/bin/env python3
"""Plan assignments and approved dates from verified, offline service metadata."""

import argparse
from datetime import date, datetime, timedelta, timezone
from fractions import Fraction
import json
from pathlib import Path
import sys

GITHUB_DATES = ("start date", "target date")
AZURE_DATES = ("Microsoft.VSTS.Scheduling.StartDate", "Microsoft.VSTS.Scheduling.TargetDate")


def parse_date(value):
    if not isinstance(value, str):
        raise ValueError("Dates must use YYYY-MM-DD.")
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("Dates must use YYYY-MM-DD.")
    return result


def name(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError("Identity and item names must be nonempty strings without surrounding spaces.")
    return value


def positive(value):
    if isinstance(value, bool):
        raise ValueError("Hours must be positive numbers.")
    try:
        number = Fraction(str(value))
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError("Hours must be positive numbers.") from error
    if number <= 0:
        raise ValueError("Hours must be positive numbers.")
    return number


def unique(values):
    result = []
    seen = set()
    for value in values:
        value = name(value)
        if value.casefold() not in seen:
            result.append(value)
            seen.add(value.casefold())
    return result


def github_scope_matches(data):
    owner, fields = data.get("owner"), data.get("field_owner")
    if not isinstance(owner, dict) or not isinstance(fields, dict):
        return False
    if owner.get("type") not in ("organization", "user"):
        return False
    if fields.get("type") != owner["type"]:
        return False
    if not isinstance(owner.get("login"), str) or not isinstance(fields.get("login"), str):
        return False
    if not owner["login"] or owner["login"].casefold() != fields["login"].casefold():
        return False
    source = data.get("field_source")
    if source in ("repository", "issue_ui"):
        # The caller verified the repository's selected issue type and fields.
        return True
    if source not in ("organization", "user"):
        return False
    if source == "organization" and owner["type"] != "organization":
        return False
    if source == "user" and owner["type"] != "user":
        return False
    # User-scoped fields belong to the authenticated user.
    return owner["type"] != "user" or owner["login"].casefold() == data["identity"]["login"].casefold()


def plan(data):
    service = data.get("service")
    if service not in ("github", "azure"):
        raise ValueError("service must be github or azure.")
    identity = data.get("identity", {})
    key = "login" if service == "github" else "upn"
    if not isinstance(identity, dict) or identity.get("verified") is not True:
        raise ValueError("The writing identity must be verified before creation.")
    principal = name(identity.get(key))
    if service == "azure" and "@" not in principal:
        raise ValueError("Azure identity must be a verified Entra UPN.")
    rows = data.get("items")
    if not isinstance(rows, list) or not rows:
        raise ValueError("items must be a nonempty array.")
    capacity = positive(data.get("hours_per_day", 8))
    if capacity > 24:
        raise ValueError("hours_per_day cannot exceed 24.")
    start = parse_date(data.get("start"))
    holidays = {parse_date(value) for value in data.get("holidays", [])}
    items, children, assignees, warnings = {}, {}, {}, {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each item must be an object.")
        item_id = name(row.get("id"))
        if item_id in items:
            raise ValueError(f"Duplicate item: {item_id}")
        items[item_id] = row
        children[item_id] = []
        if row.get("assigned_to") is not None:
            if row.get("assigned_to_verified") is not True:
                raise ValueError(f"{item_id}: explicit assignee must be verified.")
            assigned = [name(row["assigned_to"])]
        else:
            if identity.get("assignable") is not True:
                raise ValueError(f"{item_id}: current identity cannot be assigned.")
            assigned = [principal]
            if service == "github":
                template = row.get("assignees", [])
                if not isinstance(template, list):
                    raise ValueError(f"{item_id}: assignees must be an array.")
                assigned = unique([*template, principal])
        assignees[item_id] = assigned
        warnings[item_id] = []

    for item_id, row in items.items():
        parent = row.get("parent")
        if parent is not None:
            if parent not in items:
                raise ValueError(f"{item_id}: unknown parent {parent}.")
            children[parent].append(item_id)

    def descendants(item_id, visiting):
        if item_id in visiting:
            raise ValueError("Parent cycle detected.")
        if not children[item_id]:
            return [item_id]
        return [leaf for child in children[item_id]
                for leaf in descendants(child, visiting | {item_id})]

    leaves = {item_id: descendants(item_id, set()) for item_id in items}
    leaf_ids = [item_id for item_id in items if not children[item_id]]
    dependencies = {}
    for item_id, row in items.items():
        deps = row.get("depends_on", [])
        if not isinstance(deps, list) or any(dep not in items for dep in deps):
            raise ValueError(f"{item_id}: dependencies must reference known items.")
        if children[item_id] and row.get("hours") not in (None, 0):
            raise ValueError(f"{item_id}: parent hours are calculated from children.")
    for leaf in leaf_ids:
        ancestors = [leaf]
        while items[ancestors[-1]].get("parent") is not None:
            ancestors.append(items[ancestors[-1]]["parent"])
        dependencies[leaf] = {dep_leaf for ancestor in ancestors
                              for dep in items[ancestor].get("depends_on", [])
                              for dep_leaf in leaves[dep]}

    # Positions are working hours from the first working day. Fraction avoids
    # rounding a task into the following day at an exact day boundary.
    dates = []
    cursor = start

    def workday(index):
        nonlocal cursor
        if index > 36600:
            raise ValueError("Schedule exceeds 100 years.")
        while len(dates) <= index:
            if cursor.weekday() < 5 and cursor not in holidays:
                dates.append(cursor)
            cursor += timedelta(days=1)
        return dates[index]

    positions, hours, free = {}, {}, {}
    remaining = set(leaf_ids)
    while remaining:
        ready = next((leaf for leaf in leaf_ids if leaf in remaining
                      and dependencies[leaf] <= positions.keys()), None)
        if ready is None:
            raise ValueError("Dependency cycle detected.")
        effort = positive(items[ready].get("hours"))
        owner = (items[ready].get("assigned_to") or principal).casefold()
        begin = max([free.get(owner, Fraction(0))] + [positions[d][1] for d in dependencies[ready]])
        end = begin + effort
        positions[ready], hours[ready], free[owner] = (begin, end), effort, end
        remaining.remove(ready)

    approvals = data.get("approved", {})
    if not isinstance(approvals, dict) or any(item_id not in items for item_id in approvals):
        raise ValueError("approved must map known item IDs to dates.")
    output = {}
    scope = service != "github" or github_scope_matches(data)
    for item_id, row in items.items():
        begin = min(positions[leaf][0] for leaf in leaves[item_id])
        end = max(positions[leaf][1] for leaf in leaves[item_id])
        effort = sum((hours[leaf] for leaf in leaves[item_id]), Fraction(0))
        fields = row.get("fields", [])
        if not isinstance(fields, list) or any(not isinstance(field, str) for field in fields):
            raise ValueError(f"{item_id}: fields must be an array of writable field names.")
        available = {field.casefold() for field in fields}
        required = GITHUB_DATES if service == "github" else AZURE_DATES
        typed = service != "github" or bool(row.get("issue_type"))
        can_schedule = scope and typed and all(field.casefold() in available for field in required)
        proposal = None
        if can_schedule:
            first = workday(int(begin // capacity))
            last = workday(int(-(-end // capacity)) - 1)
            proposal = {"start": first.isoformat(), "target": last.isoformat()}
        else:
            warnings[item_id].append("Both writable date fields and the matching owner/type are required.")
        approved = approvals.get(item_id)
        if approved is not None:
            if not can_schedule:
                raise ValueError(f"{item_id}: cannot approve unavailable date fields.")
            if not isinstance(approved, dict) or set(approved) != {"start", "target"}:
                raise ValueError(f"{item_id}: approval requires start and target.")
            first, last = parse_date(approved["start"]), parse_date(approved["target"])
            if first < start or last < first:
                raise ValueError(f"{item_id}: approved dates are out of order.")
            for label, day in (("start", first), ("target", last)):
                if day.weekday() >= 5 or day in holidays:
                    warnings[item_id].append(f"Approved {label} {day.isoformat()} is not a working day.")
            for dep in sorted({d for leaf in leaves[item_id] for d in dependencies[leaf]}):
                given = approvals.get(dep)
                if isinstance(given, dict) and isinstance(given.get("target"), str):
                    dep_target = parse_date(given["target"])
                else:
                    dep_target = workday(int(-(-positions[dep][1] // capacity)) - 1)
                if first < dep_target:
                    warnings[item_id].append(
                        f"Approved start {first.isoformat()} precedes the target of dependency {dep} ({dep_target.isoformat()}).")
        output[item_id] = {"assignees": assignees[item_id], "hours": float(effort),
                           "days": float(effort / capacity), "proposed_dates": proposal,
                           "write_dates": approved, "warnings": warnings[item_id]}
    return {"items": output}


def utc_date(value):
    """Reduce an ISO date or timestamp to its UTC calendar date; other values pass through."""
    if not isinstance(value, str):
        return value
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value
    if stamp.tzinfo is not None:
        stamp = stamp.astimezone(timezone.utc)
    return stamp.date().isoformat()


def compare(result, readback):
    if not isinstance(readback, dict):
        raise ValueError("readback must map item IDs to observed fields.")
    errors = []
    for item_id, item in result["items"].items():
        observed = readback.get(item_id)
        if not isinstance(observed, dict):
            errors.append(f"{item_id}: missing readback.")
            continue
        actual = observed.get("assignees")
        if not isinstance(actual, list) or any(not isinstance(value, str) for value in actual):
            errors.append(f"{item_id}: missing or invalid assignees.")
        elif {value.casefold() for value in actual} != {value.casefold() for value in item["assignees"]}:
            errors.append(f"{item_id}: assignees differ.")
        for key, value in (item["write_dates"] or {}).items():
            if utc_date(observed.get(key)) != value:
                errors.append(f"{item_id}: {key} differs.")
        if item["write_dates"] is None:
            for key in ("start", "target"):
                if observed.get(key) is not None:
                    errors.append(f"{item_id}: unapproved {key} is present.")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--readback", type=Path)
    args = parser.parse_args()
    try:
        result = plan(json.loads(args.input.read_text(encoding="utf-8")))
        if args.readback:
            result["readback_errors"] = compare(result, json.loads(args.readback.read_text(encoding="utf-8")))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result.get("readback_errors") else 0
    except (OSError, ValueError, TypeError, KeyError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
