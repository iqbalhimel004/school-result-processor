# Zero-Cost Local Verification & GitHub Actions Policy

## Why this workflow exists

Private repositories on GitHub Free receive **2,000 included GitHub-hosted minutes per month** (or equivalent compute allowance). Once exhausted with paid overages disabled, GitHub Actions jobs fail before step execution (`steps=[]`, `runner_id=0`). This is an account-minute limit — **not** a Python code or test failure.

To develop cleanly at **$0 cost** without weakening test coverage or academic verification:

---

## 1. Canonical Zero-Cost Gate: Local Windows Verification (Recommended Primary)

Run the complete verification gate locally on Windows (`py -m pytest -q` and wheel packaging check) before committing or merging any change. Consumes **0 GitHub Actions minutes**:

~~~powershell
py -m pip install -e ".[test]"
py -m compileall -q src tests
py -m pytest -q

# Packaging & bundled Head Teacher signature verification
py -m pip wheel --no-deps --wheel-dir wheelhouse .
py -c "import glob, zipfile; w=glob.glob('wheelhouse/*.whl'); assert len(w)==1; z=zipfile.ZipFile(w[0]); m=[n for n in z.namelist() if n.endswith('school_result_processor/assets/headteacher_signature.png')]; assert len(m)==1 and len(z.read(m[0]))>2000, m"
~~~

Keep student PDFs, names, IDs, marks, and local audit artifacts outside the Git repository at all times (see [SECURITY.md](../SECURITY.md)).

---

## 2. Cost-Optimized `.github/workflows/ci.yml`

When hosted minutes are available or explicitly triggered:

- **Path filtering:** Runs only when `src/**`, `tests/**`, `pyproject.toml`, or `.github/workflows/ci.yml` changes. Pure documentation updates (`AGENTS.md`, `README.md`, `docs/**`) automatically consume **0 minutes**.
- **PR concurrency cancellation:** New commits pushed to a PR cancel obsolete in-progress runs immediately.
- **Matrix cost reduction:** PRs run Python `3.12` (halving PR runner minutes); `push` to `main` and manual `workflow_dispatch` run the full `["3.11", "3.12"]` matrix.
- **Pip caching & timeout:** Uses `cache: 'pip'` keyed on `pyproject.toml` and `timeout-minutes: 10`.
- **Pause switch (`ENABLE_HOSTED_CI`):**
  - While `ENABLE_HOSTED_CI` is unset, automatic pushes/PRs skip the hosted job cleanly (`0` minutes used).
  - Set repository variable `ENABLE_HOSTED_CI=true` (GitHub **Settings -> Secrets and variables -> Actions -> Variables**) after monthly quota resets to re-enable automatic hosted CI on code changes.
  - Use the **Actions -> Run workflow** (`workflow_dispatch`) button whenever an on-demand hosted check is wanted.

---

## 3. Option Comparison: Local Antigravity vs Windows Self-Hosted Runner

| Criterion | Option A: Local Execution via Antigravity / PC | Option B: Windows Self-Hosted GitHub Runner |
|---|---|---|
| GitHub billing cost | **$0** | **$0** (GitHub postponed/did not enact private self-hosted minute surcharges) |
| Persistent background service / OS footprint | None | Requires `actions/runner` agent + service + PAT registration |
| Security & secret surface | Code stays under user's direct command invocation | Runner executes workflows on local host with filesystem/network access (safe only for private single-owner repos with trusted PRs) |
| Best role | Primary fast day-to-day verification gate (Python + real PDFs locally) | Optional later if strict branch-protection status checks require GitHub-reported workflow runs every commit |

**Recommendation:** Use **Option A (Local Antigravity + Windows PC)** as the primary workflow, combined with `.github/workflows/ci.yml` optimizations for when hosted minutes reset or manual checks are triggered.

---

## 4. Scope Boundary Reminder

- **Class Eight / Shapla:** Verified end-to-end on genuine two-PDF inputs and 24 controlled mutations (see [PR10_INDEPENDENT_DELTA_ACCEPTANCE_2026_12_17.md](PR10_INDEPENDENT_DELTA_ACCEPTANCE_2026_12_17.md)).
- **Class Six / Seven:** Real school PDF extraction compatibility remains separate incomplete work and is NOT claimed complete.
