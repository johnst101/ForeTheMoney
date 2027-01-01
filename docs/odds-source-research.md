# Odds source comparison

Checked November 29, 2026. These are point-in-time observations, not proof of
future availability or permission to reuse data.

On November 30, 2026, the project owner confirmed that GolfOdds.io full-field
odds and reuse are available. On December 31, 2026, the owner confirmed that
GolfOdds.io and Slash Golf provide the data the pool needs. The steps below are
integration details for implementation.

## GolfOdds.com

- The [weekly odds page](https://golfodds.com/weekly-odds.html) showed an
  October 29-November 1 tournament and an empty odds table when checked.
  Freshness and full-field availability at the Tuesday snapshot remain unverified.
- Its [archive](https://golfodds.com/archives.html) contains tournament names,
  golfer names, and fractional win odds; it is not evidence that current odds
  will be complete.
- The site's [terms](https://golfodds.com/terms.html) restrict use to personal
  use and require written consent for public display or business use. Confirm
  permission for the planned pool and any automated collection before using it.

## GolfOdds.io

- This is a separate site. Its [data page](https://golfodds.io/tools/data)
  advertises free current tournament index and pulse JSON feeds, plus historical
  CSV archives. The index lists events with at least two fresh sources.
- The sampled [tournament index](https://golfodds.io/api/v1/tournaments) provides
  event slugs and coverage counts. The sampled
  [pulse](https://golfodds.io/api/v1/tournaments/hero-world-challenge-2026/pulse)
  contains a favorite and selected movers and price gaps, not a full-field
  odds list. The advertised feeds therefore have not been shown to satisfy
  the tier snapshot requirement.
- Its [event page](https://golfodds.io/odds/hero-world-challenge-2026) presents
  a multi-source odds board. The fetched text did not expose its full golfer
  and price data; whether it can be collected reliably and permissibly remains
  unverified. Event and golfer identities would also need mapping to the app's
  data source.
- Its [methodology](https://golfodds.io/methodology) describes frequent price
  collection and removal of prices older than 36 hours. That does not establish
  complete field coverage or sufficiently fresh odds at 8:00 a.m. Central.
- Its [feed page](https://golfodds.io/tools/data) advertises rate limits, and its
  [widget page](https://golfodds.io/tools/embed) offers free embedded widgets.
  Neither establishes permission to store and redistribute a full odds
  snapshot for the pool. Ask the site via its
  [contact page](https://golfodds.io/contact) about permitted use, attribution,
  and availability of a complete current-field feed. The site's
  [robots.txt](https://golfodds.io/robots.txt) is not a data license.

## Next steps

- GolfOdds.io is the selected direction; the project does not plan to build a
  scraper. Confirm the integration details for the intended feed.
- Confirm complete PGA Tour field coverage, odds freshness, event and golfer
  matching, and behavior for late entrants on actual tournament weeks.
- Identify how to access the confirmed full-field odds; the sampled pulse feed
  does not itself contain a full-field list.
