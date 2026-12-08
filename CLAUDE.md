# CLAUDE.md

Project guidance for Claude Code when working in this repository.

## Repository Architecture

### Django apps

Each domain should be a separate Django app (for example, `events`, `registrations`, `venues`, `accounts`, and `core`).

Within each domain app, organize code as appropriate:

```text
app_name/
├── models.py
├── managers.py          # App-specific managers only when needed
├── services.py          # Writes, business rules, workflows
├── selectors.py         # Reads, filtering, query construction
├── api/
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── permissions.py
├── tasks.py
├── signals.py           # Only when signals are genuinely appropriate
└── tests/
```

- **`services.py`:** Put business logic, mutations, workflows, and transactional operations here. Keep views thin; views should validate/request data, call services, and return responses.
- **`selectors.py`:** Put read-only query logic here: filtering, search, sorting, annotations, aggregations, and reusable queryset construction. Selectors must not mutate data.
- Keep serializers focused on API input/output validation and representation. Do not hide complex business workflows in serializers.
- Avoid putting business logic in models, views, signals, or serializers when it belongs in a service.
- Use `transaction.atomic()` for multi-step operations that must succeed or fail together.
- Avoid circular imports; import dependencies locally only when justified.

## Tooling & Runtime

- Use **`uv`** as the only Python package manager. Declare dependencies in `backend/pyproject.toml`, commit `backend/uv.lock`, add packages with `uv add`, and run commands with `uv run`. Do not use `pip install` or `requirements.txt`.
- Run everything through Docker Compose. `frontend`, `backend`, `celery`, `redis`, and `db` (PostgreSQL) are separate containers.
- Backend code lives in `backend/`, frontend code in `frontend/`.
- Django settings are split into `base`, `local`, `test`, and `production`. PostgreSQL is used in every environment.
- Deployment is local only for now, but the code and configuration must stay production-ready.

## Backend Typing (mandatory)

- Add type hints to **every** backend function and method: all parameters and the return type (including `-> None`).
- Business functions (services, selectors, validators, utilities, tasks) must also check argument types at runtime and raise `TypeError`, in this style:

```python
def add(a: int, b: int) -> int:
    if not isinstance(a, int) or isinstance(a, bool):
        raise TypeError("a must be an integer")

    if not isinstance(b, int) or isinstance(b, bool):
        raise TypeError("b must be an integer")

    return a + b


print(add(10, 20))  # 30
print(add(10, "20"))  # TypeError
```

- `bool` is a subclass of `int`, so reject it explicitly where an integer is expected.
- Methods that Django or DRF call (views, serializer hooks, model/manager overrides, middleware) need type hints; their arguments come from the framework, and request data is validated by serializers.
- Type check with `uv run mypy .` and keep it passing.

## Logging & Error Reporting

- Use `logger = logging.getLogger(__name__)`; never `print`. Log important business events and failures.
- Every log line carries the request id. Never log passwords, tokens, or personal data (names, emails, phones, form answers).
- Report errors to Sentry in backend, Celery, and frontend. Sentry stays disabled when the DSN is empty, and must not send PII.

## Caching (Redis)

- Cache expensive, frequently read data (public event page, dashboard, event stats) through `apps/core/cache.py`.
- **Every change must invalidate the cache.** When adding a model, field, or write path that affects cached data, update `apps/events/signals.py` and add a test proving the next read is fresh.
- `QuerySet.update()` and `bulk_*` skip signals: call the invalidation helper explicitly after them.
- Never rely on cached data for decisions (capacity checks, permissions). Check ownership before reading a per-organization or per-event cache.
- A Redis outage must degrade to uncached reads, not errors.
- Time-dependent data needs a short timeout that does not outlive the next state change.

## Core App: Shared Infrastructure

Create a reusable `core` app for cross-cutting behavior, including:

- Abstract timestamped/base model
- Soft-delete abstract model and manager/queryset
- Audit log model and audit recording service
- Current-user context middleware/utilities
- Common API exception handling and response conventions, if the project adopts them
- Shared permissions or utilities only when they are truly reusable

Do not place domain-specific event or registration logic in `core`.

## Soft Delete

All application-owned domain models must support soft deletion unless there is a documented reason not to (for example, ephemeral infrastructure records or carefully governed audit records).

Implement this centrally in `core` using an abstract model, custom queryset, and manager:

- Include `deleted_at` (nullable timestamp) and/or a clear deletion state.
- Default manager/queryset should return **active, non-deleted** rows.
- Provide an explicit `all_objects` manager to access both active and soft-deleted rows.
- Provide clear, tested operations such as `soft_delete()`, `restore()`, and queryset-level soft deletion.
- Soft deletion must not physically delete rows by default.
- Define how uniqueness constraints behave with deleted rows; use conditional constraints where supported and appropriate.
- Avoid accidentally cascading soft deletes or hard deletes. Document and implement related-object behavior deliberately.
- Audit restoration and deletion.
- Do not soft-delete immutable audit records. Audit retention and access must be handled explicitly.
- Any hard-delete path must be intentional, restricted, and documented.

## Audit Logging

Record an audit entry for important create, update, soft-delete, restore, and other sensitive/business actions.

Audit entries should capture, where applicable:

- Actor/user (nullable FK if a real authenticated user is available)
- Actor type or source (`user`, `system`, `anonymous`, `job`, etc.)
- A stable system actor label when no authenticated user exists (e.g. `system`)
- Action/operation
- Model/content type and object identifier
- Timestamp
- Changed fields or before/after values, with sensitive data redacted
- Request/correlation ID and source metadata when available

### Current-user tracking

- Make the current authenticated user available to audit services through a safe request-context mechanism (middleware/context-local storage or explicit actor passing).
- Prefer explicitly passing `actor` from services/tasks when practical; use context-local current-user fallback for request-driven operations.
- In background jobs, scheduled tasks, management commands, webhooks, and unauthenticated flows, record a **system actor** rather than silently omitting the audit trail.
- Never fabricate a user account or attribute a system action to an unrelated user.
- Ensure context is reset after each request/task to prevent actor leakage between concurrent requests.
- Audit logs must not recursively generate audit logs.
- Do not log passwords, tokens, secrets, or unnecessary personal/sensitive data.
- Define and test audit behavior for bulk updates, queryset operations, imports, and admin actions; Django bulk operations bypass ordinary model save hooks.
- Keep audit records append-only for ordinary application code and protect access with permissions.

## DRF API Conventions

- Use Django REST Framework for API endpoints.
- Keep API views/viewsets thin and delegate workflows to services and read queries to selectors.
- Apply authentication, authorization, object-level permissions, validation, pagination, filtering, and throttling deliberately.
- Never rely only on frontend checks for authorization.
- Use serializers for validation and response representation.
- Version APIs when needed and maintain consistent error formats.
- Add tests for permission boundaries and common failure cases.
- Avoid exposing internal exception details or sensitive audit data to clients.

## Frontend: Next.js + React + Tailwind

- Use Next.js with React and Tailwind CSS.
- Prefer TypeScript for new frontend code.
- Use reusable, accessible components and consistent design tokens.
- Keep server/client component boundaries intentional; add client components only when interactivity requires them.
- Use semantic HTML, keyboard support, visible focus states, and responsive layouts.
- Keep API access in a dedicated client/service layer rather than scattering fetch logic through UI components.
- Handle loading, empty, error, success, and disabled states.
- Respect reduced-motion preferences and ensure animation never blocks essential interaction.
- Do not hardcode secrets in client code or commit environment files containing secrets.

## Visual Design System

Every screen (home, organization sites, event pages, login, sign-up, dashboard) follows the home page's "Electric" design.

```css
--color-background: #12072B;
--color-surface: #1D1042;
--color-surface-raised: #33207A;
--color-primary: #D4FF3F;   /* lime: main actions, focus */
--color-secondary: #7B3CFF; /* violet */
--color-pink: #FF4FD8;
--color-text: #F4F0FF;
--color-muted: #BDB2E3;
```

- Large, heavy, tight headings; pill buttons; big rounded cards and solid colour blocks; the colour ring and tilted tickets as sparing decoration.
- Dashboard screens use the tokens in `frontend/src/app/globals.css`. Public pages that organizers can restyle read theme variables from `frontend/src/lib/theme.ts`.
- Dark text on lime and pink, light text on violet. Do not use lime or pink for long body text.
- Charts use the `--color-chart-*` tokens (validated for contrast and colour blindness on the dark surface), never the brand lime or pink. Give every chart a tooltip and a way to read the values as text.
- The dashboard uses a left sidebar (top bar on phones).
- The product name is `SITE_NAME` from the environment (default "Eventora"); never hardcode it.

## Page Builder

- Organization sites and event pages share one block-based drag-and-drop builder. A new block type needs: the model choices, a content serializer, an entry in `frontend/src/lib/blocks.ts` and a case in `block-view.tsx`.
- Never render raw HTML from users. Validate links and image paths on the server.
- Every drag action must also be possible with buttons (touch and keyboard).

## Motion & Interaction

Use motion purposefully, inspired by the classic animation principles below. Apply these where they improve clarity, feedback, delight, or perceived responsiveness—not indiscriminately.

1. **Squash & Stretch:** Subtle scale changes on press, drag, or responsive UI elements; preserve usability and avoid distortion of text.
2. **Anticipation / Wind-up:** Brief, restrained pre-action cues for major transitions or destructive actions; never delay urgent actions.
3. **Staging the Focus:** Direct attention to the primary action or state using hierarchy, motion, and contrast; avoid competing animations.
4. **Pose to Pose:** Define clear start, intermediate, and end states for transitions; ensure components never appear stuck between states.
5. **Follow Through:** Use small settling effects after dialogs, menus, cards, and panels arrive; keep movement restrained.
6. **Slow In, Slow Out:** Use natural easing for transitions, avoiding abrupt starts/stops except for intentional snappy feedback.
7. **Moving in Arcs:** Use gentle curved movement for floating elements, notifications, and decorative motion where it feels natural.
8. **Secondary Action:** Add supporting motion (e.g. icon, glow, or subtle background response) only when it reinforces the main action.
9. **Snappy Timing:** Keep micro-interactions quick; typical UI feedback should feel immediate, with most transitions around 120–240ms.
10. **Exaggerated Feedback:** Make important success, error, and validation states unmistakable through accessible visual and motion feedback, without being disruptive.

### Motion implementation rules

- Use CSS/Tailwind transitions and keyframes, or a small existing animation library if already adopted.
- Do not add a large animation dependency without a clear benefit.
- Prefer transform and opacity for performant animations.
- Respect `prefers-reduced-motion: reduce`; provide a reduced/no-motion alternative.
- Avoid animation on every element, continuous decorative movement, excessive bounce, and motion that harms accessibility.
- Destructive actions should use confirmation or undo where appropriate; animation is not a substitute for safeguards.

## Testing & Quality

- Add tests for services, selectors, model managers, soft-delete/restore behavior, audit actor resolution, and API permissions.
- Test anonymous/system actions and background task audit behavior.
- Test that soft-deleted records are excluded by default and retrievable through explicit manager paths.
- Test bulk operations separately because they may bypass model hooks.
- Run relevant tests, linting, formatting, and type checks after changes.
- Do not claim tests passed unless they were actually run.

## Security & Configuration

- Keep secrets in environment variables or a secret manager.
- Validate and authorize every API mutation.
- Protect audit endpoints and restrict access to sensitive fields.
- Use safe defaults for CORS, CSRF, cookies, and deployment settings.
- Never commit credentials, private keys, tokens, or production data.

## Claude Code Working Rules

- **Never commit or push.** The user reviews changes and commits them.
- Before changing code, inspect the repository structure and existing conventions.
- Make focused, coherent changes; avoid unrelated refactors.
- If a requirement is ambiguous and affects architecture or data integrity, ask before making an irreversible choice.
- Update or add tests and documentation for behavior changes.
- Do not introduce dependencies without explaining why they are needed.
- Preserve existing functionality unless the task explicitly asks to change it.
- For substantial work, summarize files changed, architectural decisions, and tests run.
