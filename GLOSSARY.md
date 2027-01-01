# ForeTheMoney Glossary

This glossary defines the shared domain language used in product and infrastructure discussions for the project.

## ForeTheMoney
The golf pool application that tracks weekly player picks and season-long PGA Tour earnings.

## Environment
A runtime context for the application, such as local development, stage, or production. Each environment has its own database connection and secret values.

## Local environment
The developer workstation setup used for building and testing the app without affecting staging or production.

## Stage environment
The pre-production deployment used to validate changes before they reach end users. It should use a dedicated database branch and deployment configuration.

## Production environment
The live deployment used by real users. It must be the most stable and protected environment.

## Secret
A sensitive configuration value, such as a database connection string or JWT signing key, that should not be stored in source control.

## Parameter Store
AWS Systems Manager Parameter Store, used to hold environment-specific secrets securely and retrieve them at runtime.

## Deployment blueprint
The implementation-level specification describing how the app is packaged, deployed, configured, and run in a given environment.

## Service
A runnable backend process or container responsible for serving the application.

## Reverse proxy
A front-facing server, such as Nginx, that accepts traffic on standard ports and forwards requests to the backend service.

## Health check
A lightweight endpoint or probe used to confirm that the application is accepting traffic and is healthy enough to serve requests.

## Database branch
A separate database instance or logical environment for a given deployment context, such as a Neon branch for stage or prod.

## Golf pool language

**Pool**:
A group of members competing against one another under shared tournament and scoring settings.
_Avoid_: League

**Pool member**:
A person competing in a pool. A person can belong to more than one pool.

**Pool owner**:
The person who created the **Pool** or accepted an ownership transfer. Each pool has exactly one owner, who may also be a **Pool member**.

**Pool invitation**:
A reusable link or code that allows a person to join a private pool during its pre-season joining window.

**Pool deletion vote**:
A blind vote by active pool members on a deletion request. Deletion by vote requires affirmative votes from at least 60% of all active pool members.

**Pending deletion**:
A pool whose deletion has been approved but whose permanent removal awaits the owner's choice to download an export or proceed without one.

**Pool export**:
A downloadable JSON file containing the historical data associated with a pool.

**Golfer**:
A PGA Tour competitor whom a pool member can select for a tournament.

**Tier**:
A group of golfers in a tournament field from which a pool member can make a pick.

**Pick**:
A pool member's selection of a golfer for a tournament and tier.

**Quarter**:
One of four pool-defined portions of a season used to determine a quarter winner.

**Season activation**:
An owner or admin's explicit confirmation that a pool will run for a new PGA Tour season, including its counted tournaments and quarter assignments.

**Projected earnings**:
An estimate of a golfer's tournament prize money based on their current leaderboard position, shown before official earnings are available.
