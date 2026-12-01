# Import and Idempotency

Initial import log:
```
preflight OK: 8 chapter rows, 32 unique sections
import committed: 640 inserted, 0 updated, 160 existing rows re-sectioned

```

Replay log:
```
preflight OK: 8 chapter rows, 32 unique sections
import committed: 0 inserted, 640 updated, 160 existing rows re-sectioned

```

The importer is transactional, local-only and keyed by deterministic UUIDs. Replay must report zero inserted rows and must not change question content.
