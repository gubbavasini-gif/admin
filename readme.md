Admin Governance Module – README
Module Name

Admin Governance Module (Task 7)

Purpose

This module gives Admins full control over the system while protecting business rules.
Admins can approve, suspend, and override actions, and every action is audit logged.

This module does NOT calculate money or commissions.
It only controls approvals and permissions.

What This Module Does
✅ Admin Responsibilities

Approve or reject agents

Approve or reject investments

Suspend or reactivate users

Perform manual overrides (with reason)

Ensure compliance and audit safety

🔐 Security Rules (STRICT)

Only users with ADMIN role can access these APIs

JWT authentication is mandatory

All routes are protected using admin_required

Suspended users cannot act

No admin can approve themselves

📊 Audit & Compliance

Every admin action creates an immutable audit log:

Admin ID

Action performed

Target entity (user / agent / investment)

Reason

Timestamp

❌ No hard deletes
✅ Only status updates
✅ Full traceability

📁 Folder Structure (Admin Module)
app/
├── api/v1/admin/
│   └── admin_routes.py        # Admin APIs
│
├── services/admin/
│   ├── user_service.py        # User suspend logic
│   ├── agent_service.py       # Agent approval logic
│   └── investment_service.py  # Investment approval logic
│
├── repositories/admin/
│   ├── user_repo.py
│   ├── agent_repo.py
│   ├── investment_repo.py
│   └── audit_repo.py
│
├── schemas/admin/
│   ├── user_schema.py
│   ├── agent_schema.py
│   └── investment_schema.py
│
├── models/
│   ├── user.py
│   ├── agent.py
│   ├── investment.py
│   └── audit_log.py
│
├── core/
│   └── permissions.py         # admin_required
│
├── database/
│   ├── base.py
│   └── session.py             # Async DB session

🔁 Request Flow (Simple)
Admin API
 → JWT + admin_required
 → Service layer (business rules)
 → Repository layer (DB update)
 → Audit log created
 → Response returned

🚦 Admin APIs
Suspend User
POST /api/v1/admin/users/suspend

Approve Agent
POST /api/v1/admin/agents/approve

Approve Investment
POST /api/v1/admin/investments/approve


✔ All APIs are async
✔ All require Admin role
✔ All write audit logs