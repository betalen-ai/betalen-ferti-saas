export interface MasterProductCreate {
  name: string;
  grade?: string;
  hsn?: string;
  local_names?: string;
  active?: boolean;
}

export interface MasterProductUpdate {
  name?: string | null;
  grade?: string | null;
  hsn?: string | null;
  local_names?: string | null;
  active?: boolean | null;
}

export interface MasterProduct {
  id: string;
  created_at: string;
  updated_at: string;
  name: string;
  grade: string;
  hsn: string;
  local_names: string;
  active: boolean;
}