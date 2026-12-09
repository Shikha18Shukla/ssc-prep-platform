# Login 500 — Diagnosis Report (2026-12-08)

## Root cause

**The backend process was not running.** At investigation start, nothing listened on port 8000 (frontend dev server on 5173 was up; `Get-NetTCPConnection -LocalPort 8000` found no listener, and the earlier uvicorn instance had exited). The frontend (Vite, proxying `/api` → `http://127.0.0.1:8000`) therefore returned 500-class errors for auth requests and the login page displayed “500 Internal Server Error”.

There is **no application-code defect in email/password login**: with a correctly configured backend (`DATABASE_URL=postgresql://postgres@127.0.0.1:5432/ssc_prep`, process-level override only), all of the following behave normally — no 500s, no traceback:

- Wrong password for an existing active account → `401 {"detail":"Invalid email or password"}`
- Unknown email → `401` (same generic response)
- Register (valid payload) → `201` with token
- Valid login → `200` with token; session created; authenticated `/api/auth/me`, exams/subjects/chapters/availability all `200`

Consequently there is **no failing function/line to report** — no exception occurred in the login path. Ruled out by inspection + reproduction: database connection (local `ssc_prep` reachable, 4 users, 56 pre-existing sessions), schema mismatch (Alembic at head `0012_auth_replacement`; no pending migrations), Argon2 verification (wrong-password path executes cleanly), session/token creation (register/login issue tokens and revocable `auth_sessions` rows), user/role lookup, missing dependencies/config, and any effect of the recent English/enum work (auth code paths untouched by it).

## Fix applied

Restarted the backend with the mandated local configuration:

```
$env:DATABASE_URL = "postgresql://postgres@127.0.0.1:5432/ssc_prep"
$env:SECRET_KEY = "local-dev-secret-key-not-for-production-123456"
$env:ENVIRONMENT = "development"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --log-level warning
```

No application code was changed for this issue. **No migration was required** (Alembic `current` = `0012_auth_replacement (head)`; the earlier `ADVANCED` enum extension was additive DDL verified separately).

## Data / session impact

- No existing users, passwords, sessions, attempts, answers, or history were modified or deleted.
- A throwaway diagnostic account (`login_diag_temp@example.com`, created solely to prove valid-login) plus its 3 sessions were deleted after verification; counts restored: users 4, attempts 71. Existing sessions (56) untouched; no real passwords were needed or exposed (diagnosis used wrong-password probes against the real account and a self-created throwaway account).

## Verification

- **API**: wrong password → 401; unknown email → 401; register → 201; valid login → 200 (all via the restarted backend).
- **Browser** (in-app, local): opened `/login`, signed in with the diagnostic account → landed on `/dashboard` (“Welcome back”); SSC → English opened the chapter list directly; Vocabulary sections rendered; **no console errors**; no test attempt was created (navigation only). Diagnostic account removed afterwards.
- **Focused tests**: `test_google_auth.py` + `test_ssc_english_sections.py` + `test_ssc_maths_sections.py` — **28 passed**.
- **Full suite**: **497 passed, 1 failed**. The single failure is the previously documented order-dependent flake `test_google_auth.py::test_id_token_verification_rejects_bad_nonce_email_issuer_and_audience`, which **passes standalone** (verified: 1 passed). It is unrelated to login serving 500s and reproduced in earlier batches before and after the English work; the suite is therefore reported honestly as 497/1, not “all passing”.
- **Frontend build**: `npm run build` **passed**.

## Files changed

**None.** No code, config, schema, or `.env` changes were made for this diagnosis. (Unrelated in-progress English changes from earlier tasks remain in the working tree untouched.)

## Git status

Working tree: same pre-existing uncommitted English changes as before this task (9 tracked files modified across the English programme; English scripts/data/tests/reports untracked). Nothing staged, committed, or pushed. Unrelated untracked files untouched.