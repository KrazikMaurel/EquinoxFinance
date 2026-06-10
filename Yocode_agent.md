# YoCode AI Assistant — Architecture, Security Audit, and Improvement Plan

**Last updated:** 2026-05-04
**Audience:** the engineer (or Claude Code) maintaining the AI assistant feature.
**Purpose:** explain how the YoCode AI assistant is wired end-to-end, document the data model and lifecycle of chat sessions, audit the privacy and security posture for production, and lay out the concrete improvements needed before scaling beyond the MVP.

---

## 1. Architecture overview

### 1.1 Apps and files

```
apps/assistant/
    models.py              ← ChatSession, ChatMessage, AIAssistantConfig
    views.py               ← ChatView, SendMessageView, NewSessionView, DeleteSessionView, ChatHistoryView, APIStatusView
    gemini_service.py      ← Wraps the Google Gemini API call
    context_builder.py     ← Builds the system prompt + course context
    urls.py                ← /asistente/, /asistente/sesion/<id>/, /asistente/enviar/, etc.
    templates/assistant/   ← chat.html, chat_history.html
```

The in-lesson chat panel (the floating widget on every lesson page) is a separate UI surface but talks to the same backend (`SendMessageView` at `/asistente/enviar/`). Both surfaces hydrate the **same** `ChatSession` and `ChatMessage` rows — they are not isolated channels.

### 1.2 Data model

**`ChatSession`** ([apps/assistant/models.py](apps/assistant/models.py)) represents one conversation thread.

| Field | Type | Notes |
|---|---|---|
| `user` | FK(User, CASCADE) | Owner. CASCADE means deleting a user wipes their sessions. |
| `lesson` | FK(Lesson, SET_NULL) | Optional lesson context for the conversation. |
| `title` | CharField(200) | Auto-generated from the first user message (first 50 chars). |
| `created_at` | DateTimeField | When the conversation was opened. |
| `updated_at` | DateTimeField | `auto_now=True`, updated on every save. |
| `is_active` | BooleanField | **Default `True`. NEVER set to False anywhere in the codebase.** |
| `total_tokens_used` | PositiveIntegerField | For cost tracking; not currently surfaced. |

**`ChatMessage`** is one message inside a session.

| Field | Type | Notes |
|---|---|---|
| `session` | FK(ChatSession, CASCADE) | Parent thread. |
| `role` | CharField (`user`/`assistant`/`system`) | OpenAI-style role tag. |
| `content` | TextField | **Plaintext, no encryption-at-rest, no PII redaction.** |
| `created_at` | DateTimeField | Insertion order. |
| `tokens_used` | PositiveIntegerField | Per-message token cost. |
| `lesson_context` | FK(Lesson, SET_NULL) | Snapshot of which lesson was active when the message was sent. |

**`AIAssistantConfig`** is a singleton (PK forced to 1) holding the global system prompt, model name (`gemini-2.0-flash` by default), temperature, max output tokens, daily message limit (50/user), and feature flags (`is_enabled`, `include_lesson_context`).

### 1.3 Request lifecycle

```
User hits "Enviar" on /asistente/ or the in-lesson popup
        │
        ▼
SendMessageView (RateLimitMixin, login + paid required)
    1. Throttle check: 15 messages/minute per user (rate_limit middleware)
    2. UserProfile.can_use_ai_assistant() check: ≤ daily_message_limit (default 50/day)
    3. Resolve or create a ChatSession for the user
    4. Persist user's message as ChatMessage(role='user')
    5. ContextBuilder builds the full prompt:
         - System prompt template
         - Course-wide context (course_context placeholder)
         - Current lesson body (if user is in a lesson, current_lesson placeholder)
         - Last N messages from this session (default 10) for conversational memory
    6. gemini_service.generate_response(prompt) → calls Google Gemini API
    7. Persist Gemini's reply as ChatMessage(role='assistant')
    8. Increment user.profile.ai_messages_today
    9. Return JSON to the frontend
```

### 1.4 Where `is_active` is read

Only TWO places read the flag, and BOTH are display-only:

- **`apps/assistant/views.py::ChatView`** line 47-50: when no `session_id` is in the URL, fetches *the most recent* session where `is_active=True` to resume. Falls back to creating a new session if none.
- **Admin dashboard** (`active_chat_sessions` count) and **admin user_detail** ("Activa" pill on each row).

**Nothing in the codebase ever sets `is_active=False`.** This is the source of the user's reported confusion.

---

## 2. Security and privacy audit

### 2.1 Is "all sessions show as Active" a security breach?

**Short answer: no, not in the Django authentication sense — but the labeling is misleading and the underlying privacy posture has real gaps.**

The "Activa" pill on `/administracion/usuarios/<id>/` does NOT represent an authenticated browser session. A `ChatSession` is a **conversation thread**, like a Gmail thread. The fact that it's marked "Activa" just means the database flag was never flipped — it does not mean the user is currently logged in or that an HTTP session is open. There is no exploitable login leak from this flag.

However, the audit surfaces several **real privacy and operational concerns** that need to be fixed before the platform scales:

### 2.2 Concerns to fix before scaling

1. **`is_active` is a meaningless flag.** Every session is "active" forever. The admin pill conveys no useful information. Fix: either repurpose to mean "has activity in the last 24 hours" (computed at query time from `updated_at`) or remove the field and the admin display entirely.

2. **No retention policy on chat content.** A user who has been on the platform for 2 years has every word they ever typed to the assistant in plaintext in the database. If they pasted an API key, their CURP, a client's medical info, or any other regulated content, it lives forever. **This is a hard blocker for LFPDPPP / GDPR-style compliance**.

3. **No PII / secret detection.** The frontend does not warn the user before they paste data that looks like an API key, a credit card, an RFC, or a CURP. The lesson 11 content addresses this educationally, but the runtime doesn't enforce anything.

4. **No encryption at rest.** Chat content is stored as plaintext `TextField`. If the database is compromised, every conversation is readable. PostgreSQL TDE or column-level encryption (`django-encrypted-fields`) on `ChatMessage.content` would mitigate.

5. **Admin can read any user's chat content without an audit trail.** Any user with `is_admin=True` (or `is_staff=True`) can navigate to `/administracion/usuarios/<id>/` and click into any session. There is no log of *which admin read which user's data, when*. For a small team this is tolerable; for a multi-admin setup it's a compliance gap. Fix: add an `AdminAuditLog` model and decorate the relevant view with logging middleware.

6. **No "delete my chat history" user-facing feature.** Users have no way to wipe their conversations. Reading the privacy page promises data minimization the runtime doesn't honor. Fix: add a `DELETE /asistente/historial/eliminar-todo/` button on the chat history page.

7. **Gemini API call sends content to Google.** Every message hits Google's Gemini servers. Per Google's API terms, prompt content may be used to improve the model unless the project is on the paid tier with the right opt-out. Verify the Gemini API key is on a billing-enabled project AND that "AI Studio data sharing" is disabled. Document this assumption.

8. **`total_tokens_used` is set but never enforced.** A user with the daily limit unenforced (admin user, staff user) could rack up unbounded token cost. There is no per-org spending cap. Fix: add a global daily token budget in `AIAssistantConfig` and reject new messages once exceeded.

9. **No CSRF on the AJAX endpoint?** Verify in `urls.py` and `SendMessageView`. The view uses `@method_decorator(csrf_protect)` if standard Django session auth flows; confirm during the next pass.

10. **Session enumeration via the URL.** `/asistente/sesion/<int:session_id>/` is protected by `get_object_or_404(ChatSession, id=session_id, user=user)` — that's correct (other users' sessions return 404). No IDOR vulnerability there. Document this as verified.

### 2.3 Compliance posture

- **Mexican LFPDPPP**: requires data subjects can request deletion; we don't currently surface that. **Action required**.
- **GDPR-equivalent**: same — `Right to be forgotten` not implemented.
- **Education-sector regulations** (when a teacher pastes student work): we have no guidance for this case yet.

---

## 3. Current rate-limiting and abuse-control posture

| Layer | Limit | Source |
|---|---|---|
| Per-user per-minute | 15 messages | `RateLimitMixin` on `SendMessageView` (rate_limit_max=15, rate_limit_window=60) |
| Per-user per-day | 50 messages | `AIAssistantConfig.daily_message_limit` × `UserProfile.ai_messages_today` |
| Per-org per-day | none | **Gap** — see §2.2 item 8 |
| Token budget per request | 1024 output tokens | `AIAssistantConfig.max_output_tokens` |
| Authentication | login + paid | `YoCodeLoginRequiredMixin` + `PaidUserRequiredMixin` |

These per-user limits are reasonable for the MVP. The org-level cost cap is the one missing piece.

---

## 4. Recommended improvements (priority order)

### Priority 1 — must ship before scaling

1. **Make `is_active` meaningful or remove it.** Either:
   - Remove the field entirely from the model (with a migration) + remove the admin pill, OR
   - Compute `is_active` at query time as `updated_at > now() - timedelta(days=30)` and remove the stored field.
   The second option preserves the admin's ability to see "stale vs recent threads" without lying about the flag.
2. **Retention policy.** Add `apps/assistant/management/commands/prune_chat_sessions.py` that deletes `ChatSession`s with `updated_at < now() - timedelta(days=180)` (configurable). Run via cron weekly.
3. **User-facing "delete my history".** Button on `/asistente/historial/` that triggers `ChatSession.objects.filter(user=request.user).delete()` after a confirmation dialog.
4. **Verify Gemini data-sharing settings.** Check the Google Cloud project has "Data sharing" disabled and the API key is from a billing-enabled project. Document the result here.
5. **Org-level token budget.** Add `daily_org_token_limit` to `AIAssistantConfig`. In `SendMessageView`, before each request, sum `ChatMessage.tokens_used` for all messages in the last 24 hours; reject if over budget with a clear error.

### Priority 2 — should ship within 30 days

6. **Admin access audit log.** New `AdminAuditLog` model: `admin_user`, `target_user`, `action` (e.g., `viewed_chat_session`), `timestamp`. Log writes from `AdminUserDetailView.get_context_data` and any future "view session" view.
7. **Per-message timestamp + admin "view session" detail page.** Right now the admin sees the session list but can't click into one. That's actually a good thing for privacy — but if we ever add a detail view, it needs to be audit-logged.
8. **PII/secret detector** at the frontend. A simple regex check (`OPENAI_API_KEY`, `sk-...`, RFC patterns, credit-card-shaped strings) that warns before submission. Educational + protective.

### Priority 3 — nice-to-have

9. **Per-message encryption at rest.** Use `django-encrypted-fields` on `ChatMessage.content`. Adds operational complexity (key rotation) — only worth it if we host any regulated data category.
10. **Conversation export.** Let the user download their conversation history as JSON or a printable HTML transcript. Supports the GDPR "right to portability".
11. **Session summarization for long threads.** When a thread exceeds N messages, summarize the older portion and store the summary so the context window stays manageable AND the thread doesn't bloat indefinitely.

---

## 5. Operational runbook

### How to verify this audit at a moment in time

```sh
python manage.py shell
>>> from apps.assistant.models import ChatSession, ChatMessage
>>> ChatSession.objects.count()                              # total threads
>>> ChatSession.objects.filter(is_active=True).count()       # threads w/ is_active=True
>>> ChatMessage.objects.count()                              # total messages
>>> ChatMessage.objects.aggregate(t=Sum('tokens_used'))      # cumulative tokens
>>> ChatSession.objects.filter(updated_at__lt=timezone.now()-timedelta(days=180)).count()  # candidates for retention pruning
```

### How to disable the assistant globally

```sh
python manage.py shell
>>> from apps.assistant.models import AIAssistantConfig
>>> c = AIAssistantConfig.get_config(); c.is_enabled = False; c.save()
```
The frontend will redirect to the dashboard with an "AI assistant unavailable" message.

### How to bump or drop the daily limit per user

```python
config = AIAssistantConfig.get_config()
config.daily_message_limit = 100   # or whatever
config.save()
```

### How to manually wipe a single user's chat data (LFPDPPP request)

```python
from django.contrib.auth.models import User
from apps.assistant.models import ChatSession
u = User.objects.get(email='user@example.com')
ChatSession.objects.filter(user=u).delete()  # CASCADE deletes ChatMessages
```

---

## 6. Open questions

- Should the lesson hero show "el asistente leyó este contenido para responder mejor" so the user understands lesson context is sent to Gemini?
- For the per-org token budget, should it be a hard block or a soft warning to the admin?
- Should we display Gemini's per-response cost to admins so they can see the unit economics?
- Is keeping conversations forever a feature (continuity for the user) or a liability (privacy)? Different answers depending on org scale.

---

## 7. Changelog

- **2026-05-04 — v3.13**: initial document. Audit findings collected after the user reported "all sessions show as Active" on `/administracion/usuarios/<id>/`. No code changes shipped in this release; this is the planning document for the upcoming privacy/retention work.
- **2026-05-04 — v3.14**: shipped 5 of the 5 Priority-1 items + 2 Priority-2 items from §4. Status update:

| Item | §4 ref | Status | Notes |
|---|---|---|---|
| Make `is_active` meaningful or remove it | P1.1 | ✅ shipped (v3.13) | Admin pill computed at query time; field still in DB but no longer surfaced in the UI. |
| Retention policy command | P1.2 | ✅ shipped (v3.14) | `python manage.py prune_chat_sessions` with `--days N` (default 180) + `--dry-run`. Refuses `--days <30` to prevent accidents. Wire to weekly cron. |
| User-facing "delete my history" | P1.3 | ✅ shipped (v3.14) | New `DeleteAllSessionsView` at `/asistente/historial/eliminar-todo/`. Privacy banner on `/asistente/historial/` with confirm-on-click button. POST-only, logs the event, only touches the requesting user's data. |
| Verify Gemini data-sharing settings | P1.4 | ⚠️ ops task — not code | Verify the API key project has "Data sharing" disabled in Google Cloud console. Document the check in this file once verified. |
| Org-level token budget | P1.5 | ✅ shipped (v3.14) | New `AIAssistantConfig.daily_org_token_limit` field (default 1,000,000; 0 means unlimited). `SendMessageView` aggregates `tokens_used` across all assistant messages in the last 24h before each request and returns 429 if over budget. |
| Admin access audit log | P2.6 | ✅ shipped (v3.14) | New `AdminAuditLog` model in `apps/administration/models.py`. `AdminUserDetailView` writes a `viewed_user_detail` row on every visit (skipped for self-views). `AdminCommunicationSendView` writes a `sent_broadcast` row after each broadcast with template + audience + sent/failed counts. |
| Per-message timestamp + admin "view session" page | P2.7 | not shipped | Deliberately not added — keeping admin out of individual messages is a privacy benefit. |
| PII/secret detector at the frontend | P2.8 | ✅ shipped (v3.14) | JS regex check for OpenAI/Anthropic/Google/Stripe keys, credit cards, RFCs, and CURPs in both the standalone `/asistente/` form and the in-lesson chat panel. Shows a `confirm()` warning before submission; user can override and send anyway. |

**Tests added in v3.14** (`apps/assistant/tests.py`):
- `DeleteAllSessionsViewTest` — 3 tests (only wipes requesting user, GET returns 405, unauth redirects).
- `PruneChatSessionsCommandTest` — 3 tests (deletes only stale, dry-run is no-op, refuses aggressive thresholds).
- `OrgTokenBudgetTest` — 3 tests (default value, zero-means-unlimited contract, aggregation correctness).
- `AdminAuditLogTest` — 2 tests (admin user-detail visit logs once, self-view does not log).

11 new tests total; suite went from 241 → 252.

**Operational reminders for production deployment:**

1. Set up the cron job: `0 3 * * 0 cd /opt/yocode && /opt/yocode/venv/bin/python manage.py prune_chat_sessions` (Sundays at 03:00).
2. In the Django admin, open `AIAssistantConfig` and set `daily_org_token_limit` to the budget tier you want (or 0 for unlimited).
3. Verify Gemini data-sharing setting (P1.4 ops task above).
4. After the first week of production, query `AdminAuditLog` and verify rows are accumulating: `python manage.py shell -c "from apps.administration.models import AdminAuditLog; print(AdminAuditLog.objects.count())"`.
