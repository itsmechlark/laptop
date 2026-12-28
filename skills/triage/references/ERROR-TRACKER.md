# Starting from an error tracker

The item is an error group in Bugsnag, Sentry, or similar, usually handed over
as a dashboard link. It has no reporter to ask and may have no ticket yet, but
it has something a written report rarely does: a record of each occurrence.

The skill body's workflow still runs in order. This file says what changes at
each step, and adds the ticket at the end. The roles and states belong to the
issue tracker, so an error group has none until a ticket exists for it.

## 1. Gather context and check for prior art

### Read the group, then its events

Take the error ID from the link, along with its filters: a release stage, a
search term, or a date range says which occurrences the maintainer was looking
at. An `event_id` names the one they had open, so start there.

Collect:

- the exception class, the message, and the first stack frame in this codebase
- first seen, last seen, and the number of events, with the filter they were
  counted under
- the release it first appeared in, and whether it still occurs on the current
  one
- the request, job, or command that raised it, and whether a retry later
  succeeded

**Compare the first event with a recent one.** One group can hold two causes
that share an exception class, and a single event can't show that.

**If the tracker isn't reachable, stop and say so.** An MCP server that is
installed but not authorized exposes only its authentication tools. Give the
maintainer the authorization link and wait. Never fill in an event's details
from the stack trace or the code.

### Look for an existing ticket

Run the skill body's three checks. For *already reported*, search the issue
tracker for the error's ID and URL, its exception class with the raising class
or job, and the symptom in domain terms. Read the error group's linked issues
too.

An open match gets the new occurrences, not a second ticket. A match that was
fixed may be a regression: check that events arrived from a release that
contains the fix before saying so.

### List who is affected

The maintainer needs this to set priority and to tell the people affected, so
collect it now rather than when asked. List the distinct tenants across the
events (the shop, account, or organization, by ID and slug), and the affected
records where the events name them.

- **Read up to about 20 events in full**, spread across the date range, and
  always the first and the last. When there are more, offer to continue, or ask
  the maintainer for the dashboard's own breakdown by tenant.
- **State the coverage.** "7 shops across all 18 events" and "7 shops in the 20
  events read, of 212" are different claims.
- **Identifiers only.** Events carry emails, phone numbers, tokens, request
  bodies, and signed URLs. None of it goes into a ticket or a comment.
- **"Not recorded" is a finding.** When the events don't carry the tenant, say
  so and suggest adding it to the error's metadata.

This fills the brief's `Impact` line: reach is the tenants, frequency is the
event count over its date range.

## 2. Recommend, then wait

Report what the group shows and which of these you recommend, before spending
anything on a reproduction:

- **A new ticket**, as a `bug`.
- **An update to an existing one.**
- **No ticket**: a transient failure that a retry recovered, or noise that
  shouldn't be reported at all. Say which, since the second is a small fix of
  its own.

## 3. Verify the claim

An event proves that the error happened, not why, so on its own it is neither
tier (a) nor tier (b). Build the failing test from the event's inputs, with
invented values in place of personal data. When the trace doesn't show the
cause, `root-cause` finds it.

If nothing reproduces it, the ticket is `needs-info` as on any tier (c), but the
missing piece is a signal rather than a reporter's answer. Name the log field or
metadata that would settle it, and make adding that the next step.

## 4. Create the ticket and link both ways

Show the maintainer the ticket before creating it: title, description, project,
issue type, and any epic. The description is for the product team, so it opens
with what users experience, and then carries:

- the error's link
- first seen, last seen, and the event count
- **Known affected** tenants, with the coverage

The stack trace and code detail go in the agent brief, posted as in the skill
body's step 5.

The ticket is also linked from the error group. That is a second write to a
shared system, so ask for it in the same question. When the available tools
can't add the link, give the maintainer the ticket URL to paste.

**Never resolve, ignore, or snooze an error group without explicit approval.**
It silences the alert for the whole team.

## Bugsnag over MCP

| To get | Call |
| --- | --- |
| The event behind a dashboard link | `bugsnag_get_event_details_from_dashboard_url` with the link; it needs no project ID |
| First and last seen, linked issues, releases, and the latest event | `bugsnag_get_error` |
| Dates and IDs of the occurrences | `bugsnag_get_events_on_an_error`; add `direction: "asc"` and `perPage: 1` for the first one |
| One occurrence in full | `bugsnag_get_event` |

- **Pass `projectId` on the last three.** Without it or a configured project,
  `bugsnag_get_error` fails with "No current project found". An event carries
  the ID at the end of its `project_url`. `bugsnag_list_projects` has it too, but returns each project's
  API key alongside, so never repeat that output.
- **The event list has no tenant data.** It leaves out the request and the
  metadata, so the tenants come only from events fetched in full.
- **A full event runs to about 100,000 characters**, nearly all of it stack
  trace, and the host saves it to a file instead of returning it. Read it
  through a filter that keeps this codebase's frames and drops the personal
  data it can name:

  ```sh
  jq '(.latest_event // .)
    | del(.breadcrumbs, .user, .device, .request.headers, .request.clientIp)
    | .exceptions[].stacktrace |= map(select(.in_project) | {file, line_number, method})' <saved file>
  ```

  The tenant is usually in `.request.params` or `.metaData`. Both can still hold
  personal data, so copy only the identifiers out.
