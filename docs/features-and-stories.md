# Feature and Story Breakdown

This is a first-pass breakdown from [requirements.md](./requirements.md).
Stories are intentionally coarse: acceptance criteria should be refined by
grilling each feature before implementation.

## Version-one features

### 1. League setup and membership

- As a person, I can create a private league so I can start a pool with friends.
- As a league owner, I can invite people with a reusable link or code that
  stops working when disabled or when the first counted tournament starts, and
  becomes usable again when the next season is activated.
- As an invited person, I can join the league before the season starts.
- As a league owner, I can grant admin rights and explicitly transfer ownership
  before leaving the league. The transfer takes effect only after the recipient
  accepts; I remain the owner until then. The recipient must be an active league
  member. An unaccepted request expires after seven calendar days, and I can
  cancel it before acceptance; the recipient can also decline it. Both parties
  are notified of requests and status changes. After transfer, I remain a
  regular member without admin privileges unless the new owner grants them
  again.
- As a league owner or admin, I can reactivate the league for each new PGA Tour
  season by reviewing and confirming its counted tournaments and quarter
  assignments.
- As league members, we can vote on a deletion request; deletion requires at
  least 60% of all active league members voting in favor. Only the owner or an
  admin can initiate a request. After two consecutive seasons without
  activation, the owner can explicitly confirm deletion without a vote.
  Voting closes after seven calendar days if the 60% threshold has not been
  reached earlier; reaching the threshold approves deletion and closes voting
  immediately. A failed vote blocks another request for 30 days.
  Eligible voters and the threshold are fixed when voting opens. Individual
  votes and running yes/no totals are hidden; members see only the final
  outcome. A completed deletion permanently removes league-specific data but
  leaves member accounts and shared tournament data intact.
- As a league owner, I can download a JSON export of the league's historical
  data from its settings at any time, and I am offered an export before
  deletion. After deletion is approved, permanent removal waits for me to
  choose whether to download the export or proceed without it. If I do not
  respond, the league remains pending deletion and is not automatically erased.
  The export may show the final vote outcome but never individual ballots or
  aggregate yes/no totals. It includes league-specific history such as member
  display names and roles, season settings, picks, scores, and standings, but
  not private account details or invitation tokens. While deletion is pending,
  members can view league history but cannot change settings, membership, or
  picks.
- As a league admin, I can remove a member while preserving their historical
  picks and standings; their future picks are cancelled and they no longer
  participate in future standings.
- As a person, I can belong to multiple leagues with separate picks and
  standings in each.

### 2. Season and tournament configuration

- As a league admin, I can manage tournament selection and quarter boundaries
  together on a season-settings page showing the chronological schedule and a
  preview of all four quarters. The schedule provides a checkbox for each
  available tournament so I can select or exclude multiple tournaments before
  saving; all available tournaments are selected by default for a new season.
  When I reopen settings for a confirmed season, I see the league's saved
  selections rather than a reset checklist.
  My edits save automatically as a private draft; I review and confirm them
  before they take effect, and members receive one notification for the
  confirmed changes. Started tournaments remain
  visible with selection controls disabled and an explanation. Quarter boundary
  controls are disabled after the league's first counted tournament starts. If
  another admin confirms changes while I have a draft, I am warned and must
  reload before confirmation. My draft is retained for comparison so I can
  discard it or reapply changes after resolving conflicts. Locks are checked
  again on confirmation, and edits that became locked require a reload.
- As a league admin, I can choose which scheduled tournaments count for the
  league.
- As a league admin, I can assign counted tournaments to four quarters, see the
  resulting ranges update as I choose the first counted tournament of each
  quarter, and ensure every quarter has at least one tournament.
- As a league admin, before the league season starts, I must select a new
  quarter start before saving if I exclude the tournament previously selected
  as that quarter's start. Once the season starts, I cannot exclude a
  quarter-start tournament.
- As a league admin, I see an explanation and cannot confirm the setup when
  fewer than four tournaments are selected or any quarter would be empty.
- As a league admin, I can request an even-split quarter recommendation and
  adjust it before confirming the changes; the recommendation is unavailable
  after the league's first counted tournament starts.
- As a league admin, I can change the inclusion of a tournament that has not
  started, including mid-season, and league members are notified. Quarter
  boundaries cannot change once the league's first counted tournament starts.
- As a league member, my saved picks for an excluded, unstarted tournament are
  preserved but do not count unless the tournament is included again. If it is
  re-included before starting, valid picks are restored automatically and
  ineligible picks are cleared; I am notified which cleared slots need review.
- As a league admin, I can see excluded tournaments marked as excluded in
  settings; members' normal picks schedules show only counted tournaments.
- As a league admin, I am notified when the PGA Tour adds a tournament after
  season setup is confirmed; it appears unchecked until explicitly included.
  Once the league season has started, it is assigned to the quarter containing
  it between the fixed boundaries.

### 3. Odds, field, and tier publishing

- As the system, I can capture a complete odds snapshot on Tuesday at 8:00 a.m.
  Central Time and retry if the odds are incomplete.
- As a league member, I can see published tiers ranked by snapshot odds, with
  the agreed world-ranking and stable-identifier tie-breakers.
- As a league admin, I can assign golfers to six tiers for a field with fewer
  than 50 golfers while preserving odds order and placing at least one golfer
  in every tier when six or more are available. If fewer than six golfers are
  available, I place golfers in distinct tiers from tier 1 downward in odds
  order, leaving the rest empty.
- As a league member, I can see updated tiers and receive an alert when a
  pre-start field entrant changes tier assignments.
- As a league admin or member, I can see when missing complete odds cause the
  tournament to be skipped for the pool; it remains in its assigned quarter
  but contributes no picks or earnings.
- As a league member, I can see withdrawals removed from the field without
  other golfers being reshuffled.

### 4. Picks and tournament lock

- As a league member, I can save up to one golfer from each tier for a counted
  tournament as soon as tiers are published, and reuse golfers in later
  tournaments; partial and changed picks save automatically without a separate
  submit action.
- As a league member, I can change my picks until the tournament's first tee
  shot; empty slots score zero and picks do not carry forward.
- As a league member, I can see my picks while they are editable; other
  members' picks, including those of admins, become visible to everyone after
  the tournament locks.
- As an affected member, I can replace a cleared pick after a late tier change
  until the replacement golfer tees off; a post-lock replacement is final.
  If the original picked golfer has already teed off, that pick remains valid.
- As a league member, I can replace a golfer who withdraws before the
  tournament-wide lock.
- As the system, I lock picks at the first tee shot and score a post-start
  withdrawal as zero, even if that golfer had not yet teed off.

### 5. Earnings and standings

- As a league member, I can see live projected earnings calculated from
  leaderboard position and purse, using the event-specific payout schedule
  where available and a standard PGA Tour payout-percentage curve applied to
  the purse otherwise; projections are labeled as projected.
- As a league member, I can see projected payouts split across occupied places
  when golfers are tied on the leaderboard.
- As a league member, I can see tournament, quarter, and season standings
  based on golfer earnings for counted tournaments.
- As a league member, I can see earnings finalized by 9:00 a.m. Central local
  time Monday, accounting for daylight saving time, when official earnings are
  available, with tied standings sharing titles. If official earnings are
  missing, projections remain visible temporarily with a clear
  unavailable-final-earnings notice and last-updated timestamp, and are replaced
  as soon as official earnings become available.
- As a league member, I can see corrected results reflected in standings if
  the earnings source later changes an official amount.

### 6. League notifications

- As an affected league member, I can find required alerts in an in-app
  notification inbox and receive device push notifications when enabled.
  Alerts remain unread until I mark them read and I can mark all alerts read.
- As a league member, I am notified of schedule or quarter changes, tier
  changes, delayed or unavailable odds that skip a tournament, corrected
  earnings, and the opening and outcome of a deletion vote.

## Feasibility and enabling work

- The owner has verified that GolfOdds.io provides full-field odds and allows
  reuse. Confirm the integration details, freshness, reliability, and coverage
  for Tuesday snapshots and late entrants. A scraper is not planned. See
  [odds-source-research.md](./odds-source-research.md) for preliminary findings.
- Verify Slash Golf availability and timing for leaderboard, official earnings,
  field, and golfer tee-time data.
- Define and validate the projection method against official tournament
  payouts, including ties and leaderboard status edge cases.
- Update the data model for league tournament selection and quarter
  assignments, odds snapshots and per-tournament tiers, picks and lock state,
  tournament/quarter/season scoring, and in-app notifications.
- Confirm the frontend and notification delivery approach as part of the stack
  decisions.

## Parked

- One-time late submission pass: excluded from version one pending a separate
  decision and verification of per-golfer tee-time availability.
- Remaining odds/API feasibility work, admin interface details, and data-model
  gaps will be resolved during implementation specifications and proofs of
  concept.
- Public league discovery and payment features: outside the friends-first
  version.

## Open questions to resolve during feature refinement

- How should the complete-snapshot requirement interact with the small-field
  rule that leaves golfers without odds out of manual tier assignments?
- What happens to a frozen quarter boundary when its anchor tournament is
  cancelled or postponed?
