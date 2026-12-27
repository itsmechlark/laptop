# Defect traces no hunk shows

Read this on the Defects axis when the diff touches a job, a queue, a callback,
or anything scheduled (the first trace), or a migration, a queue signature, a
public interface, a config key or env var, or a deletion (the second). Both defects sit
outside the changed lines, so a checklist read of the hunks finds nothing. When
the Defects axis runs as a sub-agent, give the agent this file's path.

## Deferred work

**Deferred work gets traced, not checked off.** Where the diff touches a job, a queue, a callback, or anything scheduled, the defect sits in the gap between when the work was decided and when it runs, and no hunk shows that gap. Five questions, in order: what is captured in the payload at enqueue versus read from the record at perform; what else enqueues under the same key; what happens when two of them are pending at once; in what order they run; and what a de-duplication or delete-existing step destroys when the first one wins. A retry that replays the action it was enqueued with, rather than deriving it from the record's current state, fails the first question, and that is the shape behind re-creating something the user has since cancelled.

## The deploy window

**The deploy window gets read in both worlds.** Every other check judges the repository after the merge, consistent with itself. A change doesn't land everywhere at once, though: for a window the old world and the new one are both live, and the old assumption is still written down in five places no hunk shows — old code still serving requests while the migration has already run (a dropped or renamed column, a narrowed enum, a tightened constraint); data already written in the old shape, which new code meets on its first read unless a backfill provably runs before it; work already queued with yesterday's arguments, stranded by a changed parameter list or a renamed job class; callers outside the repository (a public endpoint, an exported function, a CLI flag, a config key); and undo — what getting back costs if this is wrong in production, judged by whether the data comes back, not by whether a rollback method exists.

The test is mechanical: grep the whole repository for the old name of whatever the diff removed or changed, and every hit the diff doesn't update is a candidate. Run it the other way too — a new required env var, config key, non-null column, or argument asks for something the world doesn't have yet, and one read at boot but absent from the sample config and the deploy config breaks the first deploy.

Read the deploy and release configuration to learn how wide the window is: a fleet behind a load balancer has one, a single-process tool or a published library barely does, and where you can't tell, name the assumption the finding rests on. Such a finding cites two places — the changed line and the thing that still assumes the old behavior — or, where that dependent lives outside the repository, says what it is and that it could not be checked.

Most diffs have nothing here; this fires on migrations, queue signatures, public interfaces, config, and deletions, and an internal rename whose callers the same diff updates is not a finding.
