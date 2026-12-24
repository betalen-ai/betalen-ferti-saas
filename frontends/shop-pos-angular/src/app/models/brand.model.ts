export interface BrandCreate {
  name: string;
  manufacturer?: string;
  notes?: string;
  active?: boolean;
}

export interface BrandUpdate {
  name?: string | null;
  manufacturer?: string | null;
  notes?: string | null;
  active?: boolean | null;
}

// Notice we don't extend RecordOut here, because RecordOut requires a tenant_id.
// Since brands are now global, we only need the core fields.
export interface Brand {
  id: string;
  created_at: string;
  updated_at: string;
  name: string;
  manufacturer: string;
  notes: string;
  active: boolean;
}