# Drag Race Lip Sync Graph: User Story Backlog

Each story below maps to one GitHub issue. Copy everything under a story's heading into the issue body.
Epics = GitHub Milestones. Size is a rough guess (S ≈ 1–2 hrs, M ≈ half a day, L ≈ a day+).

## Suggested working agreement (edit freely)

- **Board columns:** Backlog → Ready → In Progress → In Review → Done
- **Sprints:** 1 week. Pull 3–5 stories per sprint. Hold a 15-minute solo retro at the end (what worked / what didn't / one change).
- **Labels:**  `backend`, `frontend`, `devops`, `documentation`, `bug`, `enhancement`
- **Branches:** `feature/US-08-wiki-fetcher`; **commits:** conventional (`feat:`, `fix:`, `docs:`, `chore:`, `ci:`)
- **PRs:** even solo, open a PR per story with `Closes #<issue>` in the description.
- **Definition of Done:** acceptance criteria met, code runs from a clean clone, tests added where relevant, README/docs updated if behavior changed, CI green (once CI exists).

## Product decisions (from the question interview)

- One node per queen across all franchises and seasons.
- One edge per lip sync per pair of participants. The arrowhead sits on the winner's end; both won = arrowheads on both ends; both lost = plain line. A 3+ way lip sync produces one edge per pair.
- Every lip sync is included and tagged with a type; visitors can filter by type.
- Prototype node = name label plus an image placeholder; real wiki images come later.
- Data updates: a manual command for new or uncollected episodes now; weekly automation later.
- Desktop first; mobile works equally well later.

---

# Epic 1: Foundations

## US-01: Reproducible project setup
**As a** developer
**I need** a fresh repo with a documented Python virtual environment
**So that** I can set up the project on any Windows machine in minutes

### Details and Assumptions
* Fresh folder and new GitHub repo; Python 3.14, `venv` + `pip` + `requirements.txt`
* `.gitignore` covers `.venv/`, `.env`, `__pycache__/`, and cache/output directories (`data/`, `reports/`) while keeping `.gitkeep` files
* Size: S

### Acceptance Criteria
```gherkin
Given a fresh clone of the repository
When I create a venv and run pip install -r requirements.txt
Then installation succeeds and python -c "import pydantic" runs without error
```

## US-02: Secrets and configuration management
**As a** developer
**I need** configuration and API keys loaded from environment variables
**So that** secrets never get committed to GitHub

### Details and Assumptions
* `.env` is gitignored; `.env.example` is committed with placeholder values
* Needed so far: Gemini API key, database URL
* Config is loaded in one place (a `config.py`) and fails fast with a clear message
* Size: S

### Acceptance Criteria
```gherkin
Given a .env file is missing GEMINI_API_KEY
When the application starts
Then it exits with an error message naming the missing variable

Given .env is listed in .gitignore
When I run git status after creating .env
Then .env does not appear as an untracked file
```

## US-03: Project board and working agreement
**As a** developer
**I need** a GitHub Projects board, labels, milestones, and a PR template
**So that** I can plan and track the work in sprints

### Details and Assumptions
* Milestones mirror the epics in this file
* Add `.github/pull_request_template.md` with a checklist taken from the Definition of Done
* Size: S

### Acceptance Criteria
```gherkin
Given the board is set up
When I create a new issue from a story in this file
Then it appears in the Backlog column with an epic label and milestone

Given a PR template exists
When I open a new pull request
Then the Definition of Done checklist is pre-filled
```

## US-04: README skeleton and architecture diagram
**As a** recruiter or visitor reviewing the repo
**I need** a README explaining what the project is and how it fits together
**So that** I can understand it in under two minutes

### Details and Assumptions
* Mermaid diagram: Wiki API → ETL (Gemini) → PostgreSQL → FastAPI → React
* Placeholder sections for setup, usage, and live demo link that get filled in as stages complete
* Size: S

### Acceptance Criteria
```gherkin
Given the README is viewed on GitHub
When the page loads
Then the Mermaid architecture diagram renders and the setup section is present
```

---

# Epic 2: Data Modeling

## US-05: Resolve open design questions
**As a** developer
**I need** documented decisions on contestant identity, edge semantics, redacted contestants, and per-node metadata
**So that** the schema and API are not redesigned mid-build

### Details and Assumptions
* Each decision recorded as a short ADR in `docs/decisions/` (context, options, decision, consequences)
* Already decided (record these in ADRs): one node per queen across all franchises and seasons; one edge per pair of participants in a lip sync; the arrowhead lands on the winner (both won = arrowheads on both ends, both lost = plain line); every lip sync is included and tagged with a type
* Still to settle: how to represent a redacted contestant, how to recognize the same queen across pages (name changes, spelling variants), and which contestant fields appear on a graph node
* Size: M

### Acceptance Criteria
```gherkin
Given the decisions and open questions listed above
When I finish this story
Then there is one ADR per topic, each stating the chosen option and the rejected alternatives
```

## US-06: Pydantic data models
**As a** developer
**I need** typed models for franchise, season, contestant, episode, and lip sync
**So that** LLM output is validated before it goes anywhere near the database

### Details and Assumptions
* `Franchise` enum; `franchise.name` doubles as the short code (e.g. `US`, `UK`, `AS_US`)
* Dates stay as `Optional[str]` in the models and are converted at the DB boundary
* Models reflect the ADRs from US-05
* A lip sync has a type (e.g. elimination, finale, top-queens, smackdown; the exact list is defined here) and a list of participants, each marked as winner or loser
* Pairwise edges are derived from the participants (one per pair), not extracted by the LLM
* Size: M

### Acceptance Criteria
```gherkin
Given a JSON payload with a missing required field
When I validate it with the LipSync model
Then a validation error is raised naming the field

Given a valid lip sync payload
When I validate it
Then a LipSync object is returned with all fields populated
```

## US-07: Database schema design and documentation
**As a** developer
**I need** an ER diagram and written schema for franchises, seasons, contestants, episodes, and lip syncs
**So that** the ORM models have a clear blueprint

### Details and Assumptions
* Mermaid ER diagram in `docs/database/schema.md`
* No hand-written `schema.sql`; tables are created by SQLAlchemy (see US-15)
* Include a nullable `image_url` on contestants now, because `create_all()` will not add columns to existing tables later (see US-36)
* Decide where pairwise edges are built: derived in the API query from participants, or stored
* Size: S

### Acceptance Criteria
```gherkin
Given the schema document
When I read it
Then every table, key, and relationship needed by the Pydantic models is described
```

---

# Epic 3: Extraction

## US-08: Wiki page fetcher with caching
**As a** developer
**I need** to fetch a season's wiki page through the MediaWiki API and cache it locally
**So that** repeated runs don't hit the API and I can work offline

### Details and Assumptions
* One API call per page; sections are extracted locally
* Cache filename includes franchise, season, and section to avoid collisions
* Set a descriptive `User-Agent` header (good API etiquette)
* Size: M

### Acceptance Criteria
```gherkin
Given a season page has not been fetched before
When I run the fetcher for that season
Then the API is called once and the result is saved under data/wiki_pages/

Given the page is already cached
When I run the fetcher again
Then no API call is made and the cached content is returned
```

## US-09: Lip sync section extraction
**As a** developer
**I need** to isolate the lip sync section from the raw wikitext
**So that** I only send relevant text to the LLM

### Details and Assumptions
* Section headings vary by season and franchise, so matching must be tolerant
* Size: M

### Acceptance Criteria
```gherkin
Given wikitext for a season that has a lip sync section
When I run the section extractor
Then only that section's text is returned

Given wikitext with no matching section
When I run the section extractor
Then a clear "section not found" result is returned and logged
```

## US-10: LLM structured extraction
**As a** developer
**I need** Gemini 2.5 Flash to turn lip sync text into validated JSON
**So that** I get structured data without hand-parsing every format

### Details and Assumptions
* Prompt lives in `prompts.py`; output is validated with the Pydantic models
* Per lip sync it extracts the type, the episode, and each participant's outcome (winner or loser)
* Strip markdown code fences before parsing; use `json.loads()` on strings
* Extracted JSON is cached in `data/extracted/` to avoid repeat LLM calls
* Size: L

### Acceptance Criteria
```gherkin
Given lip sync text for a season
When the extractor runs
Then it returns a list of LipSync objects that pass validation

Given Gemini wraps its JSON in a markdown code fence
When the response is processed
Then the fence is stripped and parsing still succeeds
```

## US-11: Rate limit and retry handling
**As a** developer
**I need** retries with backoff when the LLM or wiki API fails or rate-limits
**So that** a full run across all seasons doesn't die halfway

### Details and Assumptions
* Free-tier Gemini has request limits; the pipeline should respect them
* Already-extracted seasons are skipped via the cache, so a rerun resumes where it stopped
* Size: M

### Acceptance Criteria
```gherkin
Given the LLM returns a rate limit error
When the extractor retries
Then it waits with increasing delay and succeeds once the limit clears

Given the pipeline fails on season 9
When I rerun it
Then seasons 1–8 are served from cache and processing resumes at season 9
```

---

# Epic 4: Data Quality

## US-12: Validation report per run
**As a** developer
**I need** a report of what was extracted and what failed validation
**So that** I can see problems without reading raw JSON

### Details and Assumptions
* Written to the gitignored `reports/` directory
* Size: S

### Acceptance Criteria
```gherkin
Given an extraction run has finished
When I open the report
Then it lists each season with its lip sync count and any validation errors
```

## US-13: Data quality checks
**As a** developer
**I need** sanity checks on extracted data
**So that** LLM mistakes are caught before they reach the database

### Details and Assumptions
* Candidate checks: every participant is a contestant in that season, each lip sync has 2+ participants, a type, and an outcome per participant, no duplicate lip syncs, episode numbers are in range
* Checks live in `data_quality.py`
* Size: M

### Acceptance Criteria
```gherkin
Given an extracted lip sync with a participant who is not a contestant in that season
When the quality checks run
Then the issue is flagged in the report with season, episode, and name

Given clean data
When the quality checks run
Then the report shows zero issues
```

---

# Epic 5: Database Layer

## US-14: Local PostgreSQL with Docker Compose
**As a** developer
**I need** PostgreSQL running locally via Docker Compose
**So that** anyone can start the database with one command

### Details and Assumptions
* Docker Desktop is free for personal use
* Credentials come from `.env`
* Size: S

### Acceptance Criteria
```gherkin
Given Docker is installed
When I run docker compose up -d
Then PostgreSQL accepts connections on the configured port
```

## US-15: SQLAlchemy connection and ORM models
**As a** developer
**I need** ORM models and a connection module
**So that** tables are created from Python with no hand-written SQL

### Details and Assumptions
* Uses `Base.metadata.create_all()` for now; Alembic migrations are a later enhancement (US-31)
* Size: M

### Acceptance Criteria
```gherkin
Given an empty database
When I run the table creation script
Then all tables exist with the expected columns and relationships

Given the tables already exist
When I run the script again
Then it completes without error and without altering existing data
```

## US-16: Idempotent data inserter
**As a** developer
**I need** the loader to insert extracted data without creating duplicates
**So that** I can rerun the pipeline safely

### Details and Assumptions
* Date strings are converted to Python `date` only at this boundary
* Size: L

### Acceptance Criteria
```gherkin
Given extracted data for a season
When I run the inserter twice
Then the database contains each contestant and lip sync exactly once
```

---

# Epic 6: Load and Verify

## US-17: Full pipeline CLI
**As a** developer
**I need** a command-line entry point that runs the pipeline for chosen franchises and seasons
**So that** I can load everything or a single season easily

### Details and Assumptions
* `main.py` at the repo root; arguments for franchise and season, plus an "all" option
* Size: M

### Acceptance Criteria
```gherkin
Given the CLI is run with --franchise US --season 5
When it completes
Then only that season is fetched, extracted, validated, and loaded

Given the CLI is run with --all
When it completes
Then every franchise and season is processed and a summary is printed
```

## US-18: Spot-check verification
**As a** developer
**I need** to compare a sample of loaded data against the wiki
**So that** I trust the data before building on it

### Details and Assumptions
* Check a handful of seasons per franchise by hand and record results
* Add a few SQL sanity queries (e.g. lip syncs per season, contestants with no lip syncs)
* Size: M

### Acceptance Criteria
```gherkin
Given the database is fully loaded
When I compare five randomly chosen seasons against the wiki
Then any mismatches are logged as bug issues
```

## US-35: Incremental update command
**As a** developer
**I need** a command that collects only new or not-yet-collected episodes
**So that** I can keep the data current after an episode airs without reprocessing everything

### Details and Assumptions
* Needs a record of which episodes have already been collected
* Cached wiki pages for the in-progress season go stale every week, so the update must refetch them (e.g. a `--refresh` behavior for the current season)
* Reuses the idempotent inserter (US-16)
* The wiki may lag behind the broadcast; if there is nothing new yet, the command says so and can simply be rerun later
* Size: M

### Acceptance Criteria
```gherkin
Given episodes 1-4 of the current season are in the database and episode 5 has aired
When I run the update command
Then only episode 5 is fetched, extracted, validated, and loaded

Given nothing new has been added to the wiki
When I run the update command
Then it reports nothing to update and makes no LLM calls
```

---

# Epic 7: API

## US-19: Graph endpoint
**As a** frontend developer
**I need** a `GET /graph` endpoint returning nodes and links
**So that** the UI can render the whole graph from one request

### Details and Assumptions
* Single endpoint with client-side filtering, given the modest dataset size
* Response models are Pydantic, shared in spirit with ETL models
* Each link is one lip sync between one pair of participants (a 3-way lip sync yields 3 links) and carries the lip sync type, franchise, season, episode, and the outcome at each end so the UI can draw arrowheads
* Size: L

### Acceptance Criteria
```gherkin
Given the database is loaded
When I call GET /graph
Then the response contains a list of nodes and a list of links
And every link references node ids that exist in the nodes list

Given a three-way lip sync is in the database
When I call GET /graph
Then it appears as three links, one per pair of participants
```

## US-20: Health check and CORS
**As a** developer
**I need** a `/health` endpoint and CORS configured for the frontend origin
**So that** the hosting platform can monitor the API and the browser can call it

### Details and Assumptions
* Allowed origins come from config, not hard-coded
* Size: S

### Acceptance Criteria
```gherkin
Given the API is running
When I call GET /health
Then it returns 200 with a simple status payload

Given a request from an allowed origin
When the browser makes a cross-origin call
Then the response includes the CORS headers
```

## US-21: API tests
**As a** developer
**I need** automated tests for the API
**So that** I can refactor without breaking the frontend

### Details and Assumptions
* pytest with FastAPI's test client and a test database
* Size: M

### Acceptance Criteria
```gherkin
Given a small seeded test database
When the test suite runs
Then /graph and /health tests pass
```

---

# Epic 8: Frontend

## US-22: Render the lip sync graph
**As a** fan visiting the site
**I need** to see contestants and lip sync outcomes as an interactive graph
**So that** I can explore the history of lip syncs visually

### Details and Assumptions
* `react-force-graph`; pan, zoom, and drag supported
* Each link is one lip sync: an arrowhead on the winner's end only, arrowheads on both ends if both won, none if both lost
* Prototype node = name label with a placeholder slot for the queen's image (real images come in US-36)
* Size: L

### Acceptance Criteria
```gherkin
Given the API returns graph data
When I open the site
Then I see nodes for contestants connected by directed links

Given the graph is displayed
When I drag or zoom
Then the graph responds smoothly

Given a lip sync where queen A won and queen B lost
When the graph is displayed
Then the link has an arrowhead on A's end and none on B's end

Given a lip sync where both queens won
When the graph is displayed
Then the link has arrowheads on both ends

Given a lip sync where both queens lost
When the graph is displayed
Then the link is a plain line with no arrowheads
```

## US-23: Filter by franchise and season
**As a** fan visiting the site
**I need** to filter the graph by franchise and season
**So that** I can focus on the part I care about

### Details and Assumptions
* Filtering happens client-side on the data from `/graph`
* Size: M

### Acceptance Criteria
```gherkin
Given the full graph is displayed
When I select the franchise "UK"
Then only UK contestants and their lip syncs are shown

Given a franchise filter is active
When I clear the filter
Then the full graph is shown again
```

## US-24: Contestant details
**As a** fan visiting the site
**I need** to see a contestant's details when I click their node
**So that** I can learn who they are and how they fared in lip syncs

### Details and Assumptions
* Fields per US-05; the queen's picture is added later in US-36
* Size: M

### Acceptance Criteria
```gherkin
Given the graph is displayed
When I click a contestant node
Then a panel shows their name, franchise, season, and lip sync record
```

## US-25: Search contestants
**As a** fan visiting the site
**I need** to search for a contestant by name
**So that** I can find them in a large graph quickly

### Details and Assumptions
* Nice-to-have; schedule after the core graph works
* Size: M

### Acceptance Criteria
```gherkin
Given the graph is displayed
When I type part of a contestant's name and select a result
Then the graph centers on and highlights that node
```

## US-26: Loading and error states
**As a** fan visiting the site
**I need** clear loading and error states
**So that** the site doesn't look broken on a slow connection

### Details and Assumptions
* The free-tier API may cold-start slowly, so a loading message matters
* Size: M

### Acceptance Criteria
```gherkin
Given the API has not responded yet
When the page loads
Then a loading indicator is shown

Given the API is unreachable
When the page loads
Then a friendly error message with a retry button is shown
```

## US-33: Filter by lip sync type
**As a** fan visiting the site
**I need** to filter the graph by lip sync type
**So that** I can look at, for example, only finale lip syncs or only elimination lip syncs

### Details and Assumptions
* Types come from the data model (US-06); the filter combines with franchise and season filters (US-23)
* Assumption: queens left with no visible links are hidden; confirm during design
* Size: M

### Acceptance Criteria
```gherkin
Given the full graph is displayed
When I select the type "finale"
Then only links of that type are shown

Given a type filter and a franchise filter are both active
When the graph updates
Then only links matching both are shown
```

## US-34: Mobile-friendly experience
**As a** fan on a phone
**I need** the site to work as well on mobile as it does on desktop
**So that** I can explore the graph anywhere

### Details and Assumptions
* Starts after the desktop experience is complete
* Avoid hover-only interactions during desktop work so there is a tap equivalent for each one
* Filters move into a collapsible panel; touch pan and pinch-zoom for the graph
* Test with browser dev tools and a real phone
* Size: L

### Acceptance Criteria
```gherkin
Given a phone-sized screen
When I open the site
Then the graph fits the screen and the filters are reachable

Given the graph is displayed on a phone
When I pinch to zoom and tap a node
Then the graph zooms and the contestant details are shown
```

---

# Epic 9: DevOps and Deployment

## US-27: Continuous integration
**As a** developer
**I need** GitHub Actions to lint and test every pull request
**So that** broken code can't be merged unnoticed

### Details and Assumptions
* Python lint (e.g. Ruff) and pytest; later a frontend build step
* Add a branch protection rule requiring the check to pass
* Size: M

### Acceptance Criteria
```gherkin
Given I open a pull request with a failing test
When the workflow runs
Then the check fails and merging is blocked

Given all checks pass
When the workflow finishes
Then the PR shows a green check
```

## US-28: Containerize the API
**As a** developer
**I need** a Dockerfile for the FastAPI app
**So that** it runs the same locally and in the cloud

### Details and Assumptions
* Size: M

### Acceptance Criteria
```gherkin
Given the Docker image is built
When I run the container with the required environment variables
Then GET /health returns 200
```

## US-29: Cloud database
**As a** developer
**I need** a Supabase PostgreSQL database
**So that** the deployed app has a database

### Details and Assumptions
* Free tier; connection string supplied via environment variable
* A Storage bucket is only needed if US-36 decides to copy images instead of linking to them
* Size: M

### Acceptance Criteria
```gherkin
Given the Supabase connection string is set
When I run the pipeline loader
Then the cloud database contains the same data as the local one
```

## US-30: Deploy API and frontend
**As a** fan visiting the site
**I need** the site to be live on the internet
**So that** I can use it without running anything locally

### Details and Assumptions
* FastAPI on Render, React on Vercel; both free tiers
* Deploy automatically on merge to `main` (continuous deployment)
* Size: L

### Acceptance Criteria
```gherkin
Given a change is merged to main
When the deployment completes
Then the live site reflects the change

Given the live site is opened
When the page loads
Then the graph renders using data from the deployed API
```

---

# Epic 10: Polish and Enhancements

## US-31: Alembic migrations
**As a** developer
**I need** versioned database migrations
**So that** I can change the schema without dropping and reloading data

### Details and Assumptions
* Replaces `create_all()` (US-15) once the schema stabilizes
* Size: M

### Acceptance Criteria
```gherkin
Given a new column is added to an ORM model
When I generate and apply a migration
Then the column exists and existing rows are preserved
```

## US-32: Portfolio-ready documentation
**As a** recruiter reviewing the repo
**I need** a complete README with screenshots, a live demo link, architecture, and ADRs
**So that** I can evaluate the project quickly

### Details and Assumptions
* Include a short "what I learned / tradeoffs" section
* Size: M

### Acceptance Criteria
```gherkin
Given I open the repository's front page
When I read the README
Then I can find the live demo link, architecture diagram, setup steps, and links to the ADRs
```

## US-36: Queen images from the wiki
**As a** fan visiting the site
**I need** to see each queen's picture on her node
**So that** I can recognize her at a glance

### Details and Assumptions
* The prototype shows a name label and a placeholder (US-22); this story replaces the placeholder
* The image URL comes from the queen's wiki page and is stored in the nullable `image_url` column reserved in US-07
* Write an ADR first covering: image licensing (wiki images are often uploaded under fair use or restrictive terms that do not automatically extend to your site), linking versus copying, which image to use for a queen with several seasons, and thumbnail size and lazy loading for performance
* Add a credit and takedown contact note in the footer
* Size: L

### Acceptance Criteria
```gherkin
Given a contestant has an image_url
When her node is displayed
Then her picture is shown instead of the placeholder

Given the image fails to load or no URL exists
When her node is displayed
Then the placeholder is shown
```

## US-37: Scheduled weekly refresh
**As a** developer
**I need** the update command to run automatically every week
**So that** the site stays current without my involvement

### Details and Assumptions
* Future feature, built after US-35
* A scheduled GitHub Actions workflow is the natural free option; it needs the Gemini key and database URL as repository secrets
* Size: M

### Acceptance Criteria
```gherkin
Given the weekly schedule triggers
When the workflow runs
Then the update command runs against the cloud database and the log shows how many episodes were added

Given the workflow run fails
When I check the repository
Then the failed run is visible in the Actions tab
```
