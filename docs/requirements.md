# Fore The Money Requirements

These notes capture the current product decisions and open questions; they do not
imply that the behavior is implemented. Resolve open questions before turning
them into implementation-ready stories.

## Product scope

- A season-long PGA Tour golf pool for friends, with a possible public release
  later.
- A person can join multiple leagues, with separate picks and settings in each.
  The existing database calls a league a pool.
- Leagues are private in the friends-first version: members join through a
  unique invitation link or code created by the league admin.
- The league creator is the owner and initial admin. Admin rights may be
  granted to members. The owner must explicitly transfer ownership before
  leaving the league. A transfer takes effect only after the recipient accepts;
  the current owner remains owner until then. The recipient must be an active
  league member. An unaccepted transfer request expires after seven calendar
  days, leaving the current owner in place. The current owner can cancel the
  request before it is accepted, and the recipient can decline it; either
  action leaves the current owner in place. Notify both parties in-app, with
  push notifications when enabled, when a request is made or its status
  changes. After transfer, the former owner remains a regular member and loses
  admin privileges unless the new owner grants them again.
- The owner or a league admin must explicitly reactivate the league for each
  new PGA Tour season by reviewing and confirming that season's counted
  tournaments and quarter assignments.
- A league may be deleted after at least 60% of its members vote in favor of a
  deletion request, or after it has not been activated for two consecutive
  seasons and the owner explicitly confirms deletion without a member vote.
  Lack of activation does not trigger automatic deletion. At least 60% of all
  active league members must vote in favor of deletion. Only the owner or a
  league admin may initiate a deletion request. A vote remains open for seven
  calendar days. The result is determined at the deadline unless at least 60%
  of all active members vote in favor sooner, in which case deletion is
  approved immediately and voting closes. The eligible voters and threshold
  are fixed when the vote opens. Individual votes are blind.
- If a deletion vote fails, another request cannot be initiated for 30 days.
- A completed deletion permanently removes the league's memberships, picks,
  scores, settings, and invitation. It does not remove member accounts or
  shared tournament and golfer data.
  Running yes/no totals remain hidden; members see the final outcome only after
  the vote closes.
  Notify all active league members when a deletion vote opens, with an
  in-app alert and push notification when enabled. Notify them again when the
  vote closes, whether it passes or fails.
- The owner can download a JSON export of the league's historical data from
  league settings at any time. The deletion flow offers the owner an option to
  download an export before deletion. Once deletion is approved, permanent
  removal waits until the owner chooses to download the export or proceed
  without it. If the owner does not respond, the league remains pending
  deletion indefinitely; it is not automatically erased.
- The export includes league-specific history such as member display names and
  roles, season settings, picks, scores, and standings. It excludes private
  account details, invitation tokens, individual deletion ballots, and vote
  tallies.
- The league export may include the final outcome of a deletion vote, but must
  not include individual ballots or aggregate yes/no totals.
- While deletion is pending, the league is read-only: members can view its
  history, but no one can change settings, membership, or picks. The owner can
  export the data or complete deletion.
- The same invitation link or code is reusable during each pre-season joining
  window. It stops accepting members when the first counted tournament tees
  off and becomes usable again when the next season is activated. No new
  members join after a season begins.
- If an admin removes a member, preserve the member's historical picks and
  standings but mark them inactive. Removal cancels their picks for future
  tournaments and excludes them from future standings.
- Cash prizes are handled outside the app; payment features are not planned for
  now. Review legal considerations before supporting public real-money pools.

## Functional Requirements

### Tournaments and tiers

- Manage counted tournaments and quarter boundaries together on a league
  season-settings page, with a chronological schedule and a preview of all
  four quarters. Show each available PGA Tour tournament with a checkbox so
  admins can select or exclude multiple tournaments before saving. For a new
  season, all available tournaments are selected by default. Show a review of
  pending tournament and quarter changes and require admin confirmation before
  they take effect; send one member notification for the confirmed changes.
- When reopening settings for a confirmed season, show the league's saved
  tournament selections rather than resetting all tournaments to selected.
- Automatically save edits as a draft as they are made. Draft changes do not
  affect the league or trigger member notifications until confirmed. Each
  admin's draft is private to that admin.
- Keep started tournaments visible on the settings page, but disable their
  selection controls and explain that they cannot be changed. Disable quarter
  boundary controls once the league's first counted tournament starts.
- If the PGA Tour adds a tournament after the season setup is confirmed, show it
  unchecked by default and notify league admins, even if the league season has
  not started. An admin must explicitly include it for it to count. Once the
  league season has started, assign an included tournament to the quarter
  whose fixed boundary range contains it.
- If another admin confirms season settings while an admin has a draft, warn
  the editing admin and require a reload before confirmation. Retain the draft
  for comparison with the latest settings so the admin can discard it or reapply
  its changes, resolving conflicts before confirming.
- Recheck tournament and quarter-boundary locks when the admin confirms
  changes. Reject edits that became locked while the page was open and require
  a reload.
- A league admin selects which tournaments count and sets the cut points for
  four quarters. The app may recommend an even split, but the admin makes the
  final selection. Admins may change inclusion of tournaments that have not
  started, including mid-season, but cannot change quarter boundaries once
  the league's first counted tournament starts. Notify all league members when
  an admin changes the tournament schedule or quarter assignment.
- If an admin excludes an unstarted tournament after members have saved picks,
  preserve those picks as history. They do not count unless the tournament is
  included again. If it is re-included before starting, restore valid picks
  automatically and clear picks that no longer satisfy current tier and
  withdrawal rules. Notify affected members which cleared slots need review.
- Show excluded tournaments as excluded in season settings, but omit them from
  members' normal picks schedule.
- The admin defines the four quarters by choosing the tournament where each
  quarter begins and reviews the resulting quarter ranges before the season
  begins. The admin chooses each quarter's first counted tournament from the
  selected schedule, and the preview updates as those choices change. Each
  quarter must contain at least one counted tournament.
- Before the league season starts, if an admin excludes a tournament selected
  as a quarter's start, clear that start and require another selection before
  saving. Once the league's first counted tournament starts, quarter-start
  tournaments cannot be excluded.
- Block confirmation when fewer than four tournaments are selected or a
  quarter would be empty, and explain what the admin must fix.
- When recommended, the app divides the admin-selected counted tournaments
  into four consecutive groups as evenly as possible, adding any remainder
  to the earlier groups in tournament order. A **Recommend even split** button
  fills the quarter starts from the current selection; the admin can edit and
  review them before confirming. Disable the recommendation once the league's
  first counted tournament starts.
- Take the betting-odds snapshot Tuesday at 8:00 a.m. Central Time, accounting
  for daylight saving time. If a complete usable snapshot is unavailable,
  keep retrying and publish tiers from the first complete odds data received,
  notifying league admins and members. If complete data does not arrive before
  the tournament starts, skip that tournament for the pool. Keep it in its
  admin-assigned quarter, count no picks or earnings for it, and do not
  automatically shift quarter boundaries.
- There are six tiers. Tier 1 contains the 10 golfers with the shortest odds;
  tiers 2 through 5 each contain the next 10; tier 6 contains the rest of the
  field. Use this standard arrangement for fields of at least 50 golfers.
  With exactly 50 golfers, tier 6 is empty and scores zero. For fields with
  fewer than 50 golfers, each league admin manually assigns the available
  golfers to six tiers for their league before assignments are published and
  picks open. If at least six golfers are available, every tier must contain
  at least one golfer. Admins choose the tier boundaries, but golfers remain in
  odds order, with the normal tie-breakers applied. Handling a field with fewer
  than six golfers is allowed; assign each golfer to a distinct tier starting
  from tier 1 in odds order and leave the rest empty, with empty picks scoring
  zero. In a manually assigned small field, a golfer with missing odds remains
  unavailable and is left out until usable odds are available.
- Break equal odds at tier boundaries using world golf ranking, sorting ranked
  golfers ahead of unranked golfers. Use a stable golfer identifier if rankings
  cannot separate them.
- After publication, ignore changes in existing golfers' odds; retain their
  snapshot-based order. Late field entrants are handled separately below.
- If a golfer enters the field after tiers are published, update the tiers and
  send push notifications to league admins and players. Compare the entrant's
  current odds with the original snapshot odds without refreshing the other
  golfers' odds. Clear a pick whose golfer moves to a different tier, so the
  member can pick again for that tier. If the picked golfer has already teed
  off, keep the original pick valid and scoring instead.
- Do not update tiers for a golfer who enters after the tournament's first tee
  shot; the entrant is not available to pick.
- Keep required league alerts in an in-app notification inbox for every
  affected member, and send device push notifications when enabled. Alerts
  remain until the member marks them read, appear newest first, and can be
  marked read individually or all at once.
- If a pre-tournament entrant has no usable betting odds, leave published tiers
  unchanged and make that golfer unpickable until usable odds are available.
- Remove a golfer who withdraws before the tournament starts without moving
  the remaining golfers between tiers, even if a tier has fewer than 10.

### Picks and lock

- A league member picks one golfer from each tier for each counted tournament.
- Picks open as soon as the tournament's tiers are published.
- Partial and changed picks save automatically as the member selects them;
  there is no separate submit action.
- Each member's picks remain hidden from everyone else, including league
  admins, until the tournament locks, then become visible to all members.
- Picks can be changed freely until a single pool-wide lock at the tournament's
  first tee shot, except for the late tier-change replacement described below.
  A golfer can be picked again in subsequent weeks.
- If a tier change clears a member's pick after 5:00 p.m. Central Time on the
  day before the tournament starts, the affected member can pick a replacement
  until the replacement golfer's tee time instead of the tournament-wide lock.
  A replacement chosen after the tournament-wide lock is final immediately.
- Use the replacement golfer's first tee time from the leaderboard, normalized
  to Central Time for display and enforcement. Treat the golfer as teed off
  once that time passes unless reliable leaderboard status proves otherwise.
- If per-golfer tee times or tee-off status cannot be verified reliably,
  disable tee-time-specific replacements for tier changes and keep the
  tournament-wide first-tee-shot lock as the only supported deadline.
- A golfer who withdraws before the tournament's first tee shot can be replaced
  by resubmitting before the lock. After the tournament starts, a withdrawal
  scores zero even if that golfer has not yet teed off.
- A member with no saved picks scores zero for that tournament; picks do not
  carry forward. Saved partial picks score normally, with an empty tier worth
  zero.

### Scoring and standings

- A member's tournament score is the combined earnings of their saved golfers.
  A missed cut or withdrawal after the first tee shot scores zero for that
  golfer. No weighting is applied: higher purses at majors and signature events
  intentionally have a larger effect.
- Four quarter winners and one season winner are determined by earnings from
  the league's counted tournaments. Quarter totals reset each quarter; season
  totals continue accumulating. The same member may win both. Members tied
  on earnings share the quarter or season title.
- Use official prize money from Slash Golf via RapidAPI. Earnings are usually
  populated a few hours after a tournament and can change through Monday, after
  which results are expected to be final. Later corrections update standings
  and trigger push notifications to league admins and players.
- Finalize earnings by 9:00 a.m. Central local time on Monday, accounting for
  daylight saving time, when official earnings are available. If they are
  missing, temporarily retain projected earnings, clearly indicate that
  finalized earnings are unavailable and will be updated as soon as possible,
  and show the last-updated timestamp. Replace the projections when official
  earnings become available. A later source correction reopens and updates
  the affected results.
- Calculate projected live earnings from leaderboard positions and the purse;
  show the most up-to-date available figures. Use the event-specific published
  payout schedule when available, with a standard PGA Tour payout-percentage
  curve applied to the purse as fallback. The generic fallback curve is
  configurable so it can be reviewed and updated independently of event-specific
  payout data. For tied leaderboard positions, split the projected payouts
  across all occupied places. Live calculations
  are visibly labeled as projected until official earnings are received. If
  leaderboard data is missing or delayed, retain the last usable projection,
  clearly mark it delayed, and show the last update timestamp.
- For live projections, a golfer who withdraws or is disqualified after teeing
  off is projected to earn zero.
- Once the cut is known, a golfer who misses the cut is projected to earn zero.

### Parked: late submission pass

- A possible one-time pass, parked outside version one, would allow one late
  submission per member per season. Only golfers who have not yet teed off
  could score; already-started slots would score zero or remain blank.
- After the pass is used, a missed week would score zero. Its detailed behavior
  and whether the API provides the necessary individual tee times are unresolved.

## Non-Functional Requirements

- Start with free data access where feasible; investigate alternatives or paid
  limits if usage grows. Confirm the reliability and availability of required
  odds, leaderboard, earnings, and tee-time data.
- The current backend uses FastAPI, Pydantic, SQLAlchemy, PostgreSQL, and
  Alembic. Confirm the broader stack as the product design develops.

## Open decisions and investigation

- Odds-source investigation: GolfOdds.io is the selected free-to-start
  direction; a web scraper is not planned. The owner has verified that
  full-field odds and reuse are available. Confirm the integration details,
  freshness, reliability, and coverage for Tuesday snapshots and late entrants
  before implementing tiers and weekly picks.
- Reconcile the requirement to wait for a complete odds snapshot with the
  small-field rule allowing golfers without odds to be excluded from manual
  tier assignments.
- Define what happens when a tournament anchoring a frozen quarter boundary
  is cancelled or postponed.
- Admin interface details: Resolve how admins manage counted tournaments and
  quarter boundaries during feature refinement.
- Resolve the data-model gaps: persisted tier snapshots, league tournament
  selection, quarter and score breakdowns, pick lock and swap history, tier
  validation, and late-pass tracking if included. Review earnings and year
  types for their expected ranges and API compatibility.
- Existing models contain per-golfer leaderboard tee times, but their presence
  does not establish that the API reliably supplies them.
