Here is a specification document written in the exact same style, tone, and structure as your provided Ferti+ document. 

This specification focuses on the **User Management and Subscription Tier Restrictions**, specifically handling the rule that Free plan tenants are restricted to exactly one user (the Owner), while Paid plan tenants can invite additional users (Staff).

***

# Ferti+ Staff Management and Subscription Limits Specification

Nov 24, 2026 · @Prasad

Today, a tenant account is tied to a single owner user. In the real world, as a fertilizer shop grows, the owner needs to delegate tasks (billing, stock entry) to staff members. This document specifies the introduction of multi-user support gated by subscription tiers. **Free plan** tenants are strictly limited to **one user** (the Tenant Owner). **Paid plan** tenants can invite additional users (Staff) up to their plan's limit. This document defines the roles, invitation flow, subscription enforcement, and the necessary database and API changes.

## 1. Roles and Principles

| Role | Who | Access |
| --- | --- | --- |
| **Tenant Owner** | Fertilizer shop owner | Full access to the shop application, billing, settings, and staff management |
| **Tenant Staff** | Shop employees | Restricted access to the shop application based on assigned permissions (e.g., can create bills, cannot change settings) |

- The system enforces a **hard limit** on the number of active users based on the tenant's subscription plan.
- The Tenant Owner is always counted as user #1.
- Free plan = Max 1 user (Owner only). Paid plan = Max X users (Owner + Staff).
- Every action regarding staff (invite, remove, permission change) is written to the audit log.
- Staff members cannot upgrade the subscription or invite other staff.

## 2. Subscription Tiers and User Limits

| Plan | User Limit | Who counts toward the limit | Action when limit is reached |
| --- | --- | --- | --- |
| **Free** | 1 | Tenant Owner | "Invite Staff" button is disabled. Prompt to upgrade. |
| **Paid (Standard)** | 5 | Owner + 4 Staff | "Invite Staff" button is disabled. Prompt to upgrade. |
| **Paid (Pro)** | 20 | Owner + 19 Staff | "Invite Staff" button is disabled. Prompt to upgrade. |

## 3. Staff Invitation Flow

The Tenant Owner manages staff from the **Settings > Team** screen. 

### 3.1 Sending an Invitation
1. The Owner clicks **Invite Staff**.
2. The Owner enters the staff member's **Email** and **Mobile Number** (both required, must be unique across the platform).
3. The Owner selects **Permissions** (e.g., Billing, Inventory, Farmers).
4. The system checks the tenant's current user count against their plan limit.
   - If under the limit: The system creates a `PENDING` user record and sends an invitation email/SMS with a single-use registration link (valid for 72 hours).
   - If at the limit: The system returns a `403 PLAN_LIMIT_REACHED` error and prompts the owner to upgrade.

### 3.2 Accepting an Invitation
1. The invited staff member clicks the link and is directed to a registration screen.
2. The email and phone fields are read-only (pre-filled from the invite).
3. The staff member sets their **Password** (must meet the same complexity rules as the Owner).
4. Upon submission, the user status becomes `ACTIVE`, and the tenant's user count increases by 1.

## 4. Sign-In Behaviour and Permissions

Staff members sign in using the same `/auth/login` endpoints as the Owner. The JWT access token will now include a `role` claim (`OWNER` or `STAFF`) and a `permissions` array.

| Tenant Status | User Status | What happens on sign-in |
| --- | --- | --- |
| ACTIVE | ACTIVE | Access token and refresh token issued. App opens. |
| PENDING_REVIEW | PENDING | **"Your shop is under review. Staff access is not yet available."** |
| SUSPENDED | ACTIVE | **"Your account is suspended. Please contact support."** (No tokens) |
| ACTIVE | PENDING | **"Please check your email to complete your registration."** (No tokens) |
| ACTIVE | DISABLED | **"Your access has been revoked by the shop owner."** (No tokens) |

## 5. Database Tables

### 5.1 `org.tenants` (updated)
Add the following column to track the subscription tier.

| Column | Notes |
| --- | --- |
| subscription_plan | Enum: `FREE`, `PAID_STANDARD`, `PAID_PRO`. Default `FREE`. |

### 5.2 `org.users` (updated)
Update the existing users table to support roles and invitations.

| Column | Notes |
| --- | --- |
| role | Enum: `OWNER`, `STAFF`. Default `OWNER` for existing users. |
| invite_token_hash | SHA-256 hash of the invite token. Nullable. |
| invite_expires_at | Timestamp. Nullable. |

### 5.3 `org.staff_permissions` (new)
Stores the granular permissions for staff members. (Owner has all permissions implicitly).

| Column | Notes |
| --- | --- |
| id, user_id, tenant_id | UUIDs |
| permission_code | Enum: `CREATE_BILL`, `MANAGE_INVENTORY`, `MANAGE_FARMERS`, `VIEW_REPORTS`, `MANAGE_CREDIT` |
| created_at | Timestamp |

## 6. API Endpoints

Base path `/api/v1`. All errors use the common problem format.

### 6.1 Staff Management (Owner only)

| Method and path | Purpose | Success | Error codes |
| --- | --- | --- | --- |
| GET `/team` | List all users (Owner + Staff) in the tenant | 200 | None |
| POST `/team/invite` | Send an invitation to a new staff member | 201 | 403 `PLAN_LIMIT_REACHED`, 409 `EMAIL_EXISTS`, 409 `PHONE_EXISTS` |
| POST `/team/accept-invite` | Staff completes registration using the token | 200 | 400 `INVITE_EXPIRED`, 401 `INVITE_INVALID` |
| PATCH `/team/{userId}` | Update staff permissions | 200 | 403 (if not Owner), 404 |
| DELETE `/team/{userId}` | Revoke access (sets user status to DISABLED) | 204 | 403 (if not Owner), 404 |

### 6.2 Subscription Management

| Method and path | Purpose | Success | Error codes |
| --- | --- | --- | --- |
| GET `/subscription` | Get current plan and active user count | 200 | None |
| POST `/subscription/upgrade` | Simulate/Process plan upgrade | 200 | 400 `INVALID_PLAN`, 402 `PAYMENT_REQUIRED` |

## 7. Screens

**Shop website and app (Angular)**

- **Settings > Team:** Table listing users (Name, Role, Status, Email). "Invite Staff" button at the top.
- **Invite Modal:** Form to enter email, phone, and select permission checkboxes. Shows a warning: *"You have 1 of 1 users allowed on the Free plan. Upgrade to add more."*
- **Subscription Screen:** Shows current plan, usage (e.g., "1 / 1 Users"), and an "Upgrade" button.
- **Staff Registration Screen:** Clean layout showing the shop name they are joining, asking them to set a password.

## 8. Security and Privacy

- **Token Security:** The invite token sent via email must be cryptographically secure, single-use, and hashed in the database.
- **Strict Authorization:** All `/team/*` endpoints must check if the requesting user's `role` is `OWNER`. Staff must not be able to invite others or delete accounts.
- **Data Isolation:** Staff members can only query data where `tenant_id` matches their own.
- **Downgrade Handling:** If a tenant downgrades from a Paid plan to a Free plan while having active Staff, the system must restrict access. The Owner will be prompted to either remove staff or upgrade. The system will disable Staff logins until the user count is compliant with the plan.

## 9. Acceptance Criteria

1. A tenant on the Free plan attempting to call `POST /team/invite` receives a `403 PLAN_LIMIT_REACHED` error.
2. A tenant on a Paid plan can successfully invite a staff member, up to the allowed limit.
3. Invited staff cannot log in until they complete the invite flow and set a password.
4. Staff members cannot access `/team/invite` or `/subscription/upgrade` endpoints (returns `403 FORBIDDEN`).
5. The JWT token issued to staff contains `role: "STAFF"` and the correct `permissions` array.
6. When a staff member is deleted via `DELETE /team/{userId}`, their status becomes `DISABLED` and their active refresh tokens are revoked immediately.
7. Every staff invite, permission change, and removal creates an `audit_log` entry with the actor being the Tenant Owner.
8. A downgrade check runs on login: if a tenant is on a Free plan but has more than 1 active user, the Owner is forced to the Subscription screen, and all Staff are denied token issuance.

## 10. Ready-to-Paste Prompt for GitHub Copilot

Attach this document and the README.

```
Implement the Ferti+ Staff Management and Subscription Limits in the attached specification across beta_organization, api-gateway and the Angular app.

Backend (FastAPI, PostgreSQL, SQLAlchemy, Alembic): 1) Add 'subscription_plan' to org.tenants. 2) Update org.users with 'role', 'invite_token_hash', 'invite_expires_at'. 3) Create org.staff_permissions table. 4) Implement endpoints for inviting staff (POST /team/invite), accepting invites (POST /team/accept-invite), and managing team (GET, PATCH, DELETE /team). 5) Enforce subscription limits: check tenant.subscription_plan and count of active users before allowing invites. Return 403 PLAN_LIMIT_REACHED. 6) Enforce Role-Based Access Control: only OWNER can access /team endpoints. 7) Update JWT generation to include role and permissions claims. 8) Implement subscription GET and POST (upgrade) endpoints. 9) On login, if tenant is FREE but has >1 user, block STAFF login and notify OWNER.

Frontend (Angular standalone components, Bootstrap 5.3, ng-bootstrap, Reactive Forms): Settings > Team screen with a list of users. Invite Staff modal with email, phone, and permission checkboxes. Show usage limits clearly and disable invite button when at limit. Staff registration screen for accepting invites. Subscription management screen showing current plan and upgrade options.

Add unit tests for subscription limit enforcement, RBAC, invite token expiry, and audit log writes for team actions.