# MOMATO | Phase 1 review · 29 December 2026

Source of truth is the runnable Python in MOMATOz.zip. This is a source and isolated test review. There is no live MomatoDB connection or backup here. The local schema, existing values, triggers, collation, ODBC driver and applied migrations remain unverified. The archive includes private configuration, Git history and installed environments. Do not publish it. Replace any shared secrets locally. The older audit text is a concatenated snapshot, not executable source.

## Baseline

Seven unittest checks passed with throwaway settings. Three cover imports and missing configuration. Four cover schema boundaries and legacy status vocabulary. None executes a SQL Server statement. The dependency freeze is UTF-16 and includes transitive packages. This review used Python 3.12 and SQLAlchemy 2.0 instead of the Windows environment. The 24 handlers in backend/main.py include the welcome route.

| Area | Present | Gap and action |
|---|---|---|
| database.py, model.py | Trusted SQL Server, seven models, unique email and phone, one cart per user, cart line uniqueness, order item snapshots | Duplicate cart uniqueness declaration, integer menu prices, no categories, addresses, fees or payments. Preserve IDs and order snapshots. |
| create_table.py, migrations.py | Metadata creation and two named constraint checks | Import runs DDL. Name checks can duplicate equivalent constraints. Inspect actual columns and keys before additive changes. |
| auth.py, security.py, bootstrap_admin.py | Expiring bearer tokens, bcrypt and interactive admin | No logout or suspension. Login can raise on invalid bcrypt data. Strengthen new credentials and invalidate sessions on access changes. |
| Registration, login and profile (3) | Customer role fixed at registration, cart created transactionally | Missing edit, addresses and staff provisioning. Weak format and length checks. |
| Restaurant and food CRUD (10) | Admin restaurant writes, scoped food writes, restaurant filter | Unhandled dependent deletes, nullable updates, unreachable restaurant reassignment branch. Add availability, categories and search. |
| Cart (4) and customer orders (4) | Quantity limits, single kitchen, server totals, item snapshots and transactional checkout | Bearer identity alone on customer routes. No clear, availability, delivery, payment or cart serialization. |
| Staff orders (2) | Conditional transition updates, restaurant checks | Listing matches any item then returns all items. Require a single owner for staff. No sales reporting. Legacy confirmed and ready need compatibility. |
| README, BACKEND_AUDIT, tests | Setup notes and proposed fixes | Prior audit describes absent POST /admin/staff, stricter validation and customer guards. Test actual behavior. |
| UI | No React source | Build public catalogue, customer checkout and tracking, staff kitchen, admin operations. |

## Plan

Keep backend.main:app, SQLAlchemy Core transactions, existing registration, catalogue operations, JWT and bcrypt. Separate dependencies, routers and transaction services. Follow phases 2–3 for access control and versioned schema changes, 4–7 for customer, staff, admin and payment workflow, 8–9 for React and integration, 10–12 for regression tests, documentation and packaging. Use isolated data. Validate SQL Server on a restored copy before any live upgrade.
