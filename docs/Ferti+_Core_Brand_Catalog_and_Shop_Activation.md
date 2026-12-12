
# Ferti+ Core Brand Management Specification

Nov 26, 2026 · @Prasad 

-FERTI-3-Core Brand Management Specification

Currently, a shop owner must manually type in every brand (and manufacturer) they sell, as seen in the "Brands" settings page. This leads to typos, duplicate brands across different shops, and a poor onboarding experience. This document specifies the introduction of a **Core Brand Catalog**. The Ferti+ platform will maintain a master list of standard fertilizer, pesticide, and seed brands available in India. Shop owners will no longer create brands from scratch; instead, they will browse the Core Catalog and **activate** the brands they carry. This replaces the manual "Add Brand" flow. 

## 1. Principles

- **Platform Owned**: The Super Admin controls the master list of brands. Shop owners cannot create new brands in the core catalog (they can only request additions).
- **Shop Specific**: Activating a brand adds it to the shop's specific `tenant_brands` list, making it available for creating products and stock.
- **No Duplication**: A brand exists only once in the database (e.g., "IFFCO" or "Coromandel"). Thousands of shops will reference the same brand ID.
- **Offline Ready**: The Core Catalog must be seedable via SQL migrations so that new environments (or local dev) have the standard brands pre-loaded.

## 2. Data Model Changes

We will separate the concept of a "Core Brand" from a "Shop's Active Brand".

### 2.1 `inventory.core_brands` (New Table)
This table holds the master list maintained by Ferti+.
| Column | Type | Notes |
| --- | --- | --- |
| `id` | uuid | Primary key |
| `name` | text | Unique, required (e.g., "IFFCO", "Bayer", "Mahindra") |
| `manufacturer` | text | Required (e.g., "Indian Farmers Fertiliser Cooperative") |
| `category` | text | Enum: `FERTILIZER`, `PESTICIDE`, `SEED`, `MACHINERY` |
| `is_active` | boolean | Default true. If false, it disappears from the owner's picker. |
| `created_at` | timestamptz | |

### 2.2 `inventory.tenant_brands` (Replaces old `brands` table)
This table acts as a mapping between a Tenant and the Core Brands they carry.
| Column | Type | Notes |
| --- | --- | --- |
| `id` | uuid | Primary key |
| `tenant_id` | uuid | Foreign key to `org.tenants` |
| `core_brand_id` | uuid | Foreign key to `inventory.core_brands` |
| `status` | text | Enum: `ACTIVE`, `INACTIVE` (soft delete for the shop) |
| `created_at` | timestamptz | |

*Unique constraint on `(tenant_id, core_brand_id)`.*

## 3. User Flow: Shop Owner Experience

The "Add Brand" button on the Brands page will change to **"Add from Catalog"**.

1. **Search & Filter**: The owner clicks "Add from Catalog". A modal opens showing the Core Brand list. It has a search bar and filters (e.g., "Show only Fertilizers").
2. **Selection**: The owner checks the boxes next to the brands they sell (e.g., checking IFFCO and Coromandel).
3. **Activation**: The owner clicks "Add Selected". The system creates `tenant_brands` records with the status `ACTIVE`.
4. **Deactivation**: If a shop stops selling a brand, they click "Deactivate" (as seen in your screenshot). This changes the `tenant_brands.status` to `INACTIVE` but **does not delete it**. This preserves historical data (so old bills still show the correct brand).
5. **Request a Brand**: If a shop owner cannot find a brand, they click "Request Brand". This sends a notification to the Super Admin.

## 4. Super Admin Experience

A new section in the Operations Console: **Catalog Management > Brands**.

- **View List**: See all `core_brands` in the system, including how many shops have activated them.
- **Add Brand**: Create a new `core_brand`. The system checks for duplicates (similar names).
- **Edit Brand**: Fix typos in the core brand name or manufacturer. *Note: Because shops reference the brand ID, fixing a typo here automatically fixes it for all shops.*
- **Deactivate Brand**: If a manufacturer goes out of business or a product is banned, the admin can set `is_active = false`. It disappears from the shop's catalog picker, but existing shops can still see it until they deactivate it.
- **Review Requests**: See list of "Requested Brands" from shop owners. They can either approve them (creating a new Core Brand) or reject them.

## 5. API Endpoints

Base path `/api/v1`.

### 5.1 Shop Owner Endpoints (Role: OWNER, STAFF)
| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/catalog/brands` | Search the Core Catalog. Query params: `?search=IFFCO&category=FERTILIZER` |
| GET | `/shop/brands` | Get the list of brands this specific shop has activated (replaces the current list view). |
| POST | `/shop/brands` | Activate brands. Body: `{ "core_brand_ids": ["uuid1", "uuid2"] }` |
| PATCH | `/shop/brands/{id}` | Change status to `INACTIVE` (Deactivate) or `ACTIVE`. |
| POST | `/shop/brands/request` | Request a brand not in the catalog. Body: `{ "name": "New Brand", "manufacturer": "XYZ" }` |

### 5.2 Super Admin Endpoints (Role: SUPER_ADMIN)
| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/admin/catalog/brands` | List all core brands. |
| POST | `/admin/catalog/brands` | Create a new core brand. |
| PATCH | `/admin/catalog/brands/{id}` | Update name, manufacturer, or `is_active` status. |
| GET | `/admin/catalog/brand-requests` | View brand requests from shops. |
| POST | `/admin/catalog/brand-requests/{id}/approve` | Approve request and create the core brand. |

## 6. Database Seeding (Initial Data)

When deploying this feature, we must populate `inventory.core_brands` with the most common Indian brands. The Alembic migration will include a seed script with the following initial data (sample):

- **Fertilizers**: IFFCO (DAP, NPK), Coromandel (Gromor), RCF (Urea), KRIBHCO, Chambal, Tata Chemicals (Paras), Deepak Fertilisers.
- **Pesticides**: Bayer, Syngenta, UPL, PI Industries, Dhanuka, Coromandel.
- **Seeds**: Mahyco, Nuziveedu, Kaveri Seeds, Monsanto (Bayer), Rasi Seeds.

*(The compliance advisor will provide the final CSV list of ~200 standard brands).*

## 7. Impact on Other Specifications

- **Inventory Section**: Products will no longer reference a text-based brand name. They will reference `core_brand_id`. The UI will show the brand name from the Core Catalog.
- **Audit Log**: Activating or deactivating a brand writes an entry to `audit_log` with `entity_name: "inventory.tenant_brands"`.

## 8. Acceptance Criteria

1. A shop owner clicking "Add Brand" sees a searchable modal of the pre-seeded Core Brands, not an empty form.
2. A shop owner cannot create a brand with a duplicate name in the core catalog. They can only activate an existing one.
3. Deactivating a brand in the shop hides it from the "Add Product" dropdown but keeps historical bills intact.
4. If a Super Admin corrects a typo in a Core Brand name (e.g., changing "IFFCOO" to "IFFCO"), all shops that have activated that brand instantly see the corrected name.
5. The database has seed data for at least 50 common Indian brands on fresh install.
6. The audit log tracks when a shop owner adds a brand to their shop or removes it.

## 9. Ready-to-Paste Prompt for GitHub Copilot

Attach this document and the README.

```
Implement the Ferti+ Core Brand Management in the attached specification across beta_organization, api-gateway and the Angular app.

Backend (FastAPI, PostgreSQL, SQLAlchemy, Alembic): 1) Create migration for `inventory.core_brands` (id, name, manufacturer, category, is_active) and `inventory.tenant_brands` (id, tenant_id, core_brand_id, status). 2) Write a seed script in the migration to populate at least 50 common Indian fertilizer/pesticide brands. 3) Update the existing `brands` table logic: products must now reference `core_brand_id`. 4) Create API endpoints: GET /catalog/brands (search core), GET /shop/brands (list active for tenant), POST /shop/brands (activate core brands), PATCH /shop/brands/{id} (deactivate). 5) Create Admin endpoints to manage `core_brands` and approve "Request Brand" submissions. 6) Ensure audit_log records tenant_brands status changes.

Frontend (Angular standalone components, Bootstrap 5.3, ng-bootstrap): Replace the manual "Add Brand" form with a modal that queries the Core Catalog, allows multi-select checkboxes with search, and activates them for the shop. Update the Brands list view to show the brand name and manufacturer from the Core Catalog, and a "Deactivate" button that soft-deletes it for that shop.

Add unit tests to prove a shop owner cannot activate a non-existent core brand, and that deactivating a brand does not delete historical product associations.
```