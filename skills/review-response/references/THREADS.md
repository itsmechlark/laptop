# Assembling threads and reading their state

A review is a conversation, and most of what you fetch needs nothing from you.
This is how to collect it and work out which threads are actually live. Read it
at step 1; the decision table it feeds is in the skill body.

Three places hold it:

| You need | Where it lives |
| --- | --- |
| Threads, their replies, and whether each is resolved | **GraphQL only** — `reviewThreads` |
| Review state, when it was submitted, and requests in its body | REST — `pulls/{n}/reviews` |
| Requests in the PR conversation | `gh pr view --json comments` |

## 1. Fetch the threads

```sh
gh api graphql --paginate -f owner='<owner>' -f repo='<repo>' -F number=<n> -f query='
  query($owner:String!, $repo:String!, $number:Int!, $endCursor:String) {
    repository(owner:$owner, name:$repo) {
      pullRequest(number:$number) {
        reviewThreads(first:100, after:$endCursor) {
          pageInfo { hasNextPage endCursor }
          nodes {
            id isResolved isOutdated path line
            comments(first:100) {
              totalCount
              nodes { databaseId author { login } createdAt body }
            }
          }
        }
      }
    }
  }' --jq '
  .data.repository.pullRequest.reviewThreads.nodes[]
  | { thread_id:   .id,
      root:        .comments.nodes[0].databaseId,
      resolved:    .isResolved,
      outdated:    .isOutdated,
      path, line,
      missing:     (.comments.totalCount - (.comments.nodes | length)),
      last_author: .comments.nodes[-1].author.login,
      last_at:     .comments.nodes[-1].createdAt,
      comments:    [.comments.nodes[] | {user: .author.login, at: .createdAt, body}] }'
```

`thread_id` is the thread's node id, needed to resolve it later. `root` is the
REST id of its first comment, needed to reply to it. They are not
interchangeable. A `missing` above 0 is a thread longer than 100 comments: read
the rest before judging who spoke last.

```sh
gh api repos/{owner}/{repo}/pulls/<n>/comments --paginate \
  --jq '.[] | select(.id == <root> or .in_reply_to_id == <root>) | {user: .user.login, at: .created_at, body}'
```

**Don't rebuild every thread from that REST list.** `--jq` runs once per page
there, so a thread whose root and reply land on different pages comes back as
two, and the first looks as if you never answered it.

## 2. Fetch the review states

```sh
gh api repos/{owner}/{repo}/pulls/<n>/reviews --paginate \
  --jq '.[] | {user: .user.login, state, submitted_at, html_url, body}'
```

`state` is `APPROVED`, `CHANGES_REQUESTED`, `COMMENTED`, or `DISMISSED`. Keep
`submitted_at` — the timestamp is what decides whether an approval settles a
given thread. A reviewer can approve more than once; the latest per reviewer is
the one that counts.

## 3. Pick up requests outside the threads

Read each review's `body` from the call above, and each conversation comment
from the `gh pr view` call in the skill's step 1. One that asks for something is
an item, keyed by its URL: `html_url` on a review, `url` on a comment. It has no
resolved flag, so its state comes from the conversation: answered when a later
comment of the author's quotes or plainly addresses it, new otherwise. Reply
with `gh pr comment`, quoting the request, since nothing else ties the answer to
it. There is nothing to resolve afterwards.

## 4. Decide each thread's state

Every thread falls into exactly one state:

| `resolved` | Last comment by | Approving review after it? | State |
| --- | --- | --- | --- |
| true | — | — | **Resolved** — skip entirely |
| false | reviewer, no author reply in the thread | — | **New** |
| false | reviewer, following an author reply | — | **Reopened** or **Accepted** — read it |
| false | author | no | **Awaiting reviewer** |
| false | author | yes | **Settled by approval** |

The last-comment-by test can't separate **Reopened** from **Accepted** — only the
content can. A reviewer reply that disputes, asks, or raises something new is
Reopened and needs work; one that agrees or acknowledges ("makes sense", "ah,
right", a thumbs-up in prose) is Accepted and needs none. Read the body; don't
infer from the fact that they spoke.

"Approving review after it" means a review by that reviewer with
`state: APPROVED` whose `submitted_at` is later than the thread's `last_at`.
Compare the timestamps; don't assume an approval anywhere on the PR covers
every thread. An approval submitted before your reply settles nothing, and one
submitted before a thread even started certainly doesn't.

A reviewer who approves and then leaves new comments has opened live threads,
not settled ones — those comments postdate the approval.

## 5. Resolving, once the user says so

Only threads in **Settled by approval**, and only after the response report has
been cleared. The mutation takes `thread_id` from step 1:

```sh
gh api graphql -f threadId='<thread-node-id>' -f query='
  mutation($threadId:ID!) {
    resolveReviewThread(input:{threadId:$threadId}) {
      thread { id isResolved }
    }
  }'
```

Check `isResolved: true` came back before reporting it done.

Never resolve anything in the other states. **Awaiting reviewer** in particular
looks resolvable — you replied, the work is done, nothing is outstanding on your
side — and resolving it is how a reviewer's open question disappears before they
have read the answer.

## Non-GitHub hosts

The states are the same; the plumbing differs. GitLab exposes threads directly
(`/merge_requests/{iid}/discussions`, each with `resolved` and its notes
already grouped) and approvals separately (`/approvals`), so steps 1–3 collapse
into two calls. Bitbucket exposes comment threads with a `resolution` object.
Map onto the same five states and the rest of the skill applies unchanged.
