export interface CategoryCreate {
  name: string;
  product_type: string;
  active?: boolean;
}

export interface CategoryUpdate {
  name?: string | null;
  product_type?: string | null;
  active?: boolean | null;
}

// Global category (no tenant_id) — mirrors Brand.
export interface Category {
  id: string;
  created_at: string;
  updated_at: string;
  name: string;
  product_type: string;
  active: boolean;
}