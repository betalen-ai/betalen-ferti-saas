
export interface Tenant {
  id: string;
  name: string;
  gstin: string;
  status: string;
}



export interface TenantUpdate {
  // Basic details
  name?: string | null;
  subdomain?: string | null;

  // Business details
  address?: string | null;
  gstin?: string | null;
  phone?: string | null;
  logo_url?: string | null;
  shop_types?: string[] | null;
  pan?: string | null;

  // Address details
  address_line?: string | null;
  village_town?: string | null;
  mandal_taluk?: string | null;
  district?: string | null;
  state?: string | null;
  pincode?: string | null;

  // Location
  latitude?: number | null;
  longitude?: number | null;

  // Business experience
  years_in_business?: number | null;
  farmers_served_range?: string | null;
  current_system?: string | null;

  // Referral details
  referral_code?: string | null;
  heard_from?: string | null;

  // Licences
  fertilizer_licence_no?: string | null;
  fertilizer_licence_expiry?: string | null;

  pesticide_licence_no?: string | null;
  pesticide_licence_expiry?: string | null;

  seed_licence_no?: string | null;
  seed_licence_expiry?: string | null;

  // Preferences
  language?: string | null;
  alternate_mobile?: string | null;

  // Consent
  consent_terms_version?: string | null;
  consent_whatsapp?: boolean | null;
}



export interface TenantDetails {
  // Basic details
  id: string;
  name: string;
  subdomain: string | null;
  subscription_plan: string;
  status: string;
  created_at: string | null;

  // Business details
  address: string | null;
  gstin: string | null;
  phone: string | null;
  logo_url: string | null;
  shop_types: string[];
  pan: string | null;

  // Address details
  address_line: string | null;
  village_town: string | null;
  mandal_taluk: string | null;
  district: string | null;
  state: string | null;
  pincode: string | null;

  // Location
  latitude: number | string | null;
  longitude: number | string | null;

  // Business experience
  years_in_business: number | null;
  farmers_served_range: string | null;
  current_system: string | null;

  // Referral details
  referral_code: string | null;
  heard_from: string | null;

  // Licences
  fertilizer_licence_no: string | null;
  fertilizer_licence_expiry: string | null;

  pesticide_licence_no: string | null;
  pesticide_licence_expiry: string | null;

  seed_licence_no: string | null;
  seed_licence_expiry: string | null;

  // Preferences
  language: string;
  alternate_mobile: string | null;

  // Review details
  submitted_at: string | null;
  reviewed_at: string | null;
  reviewed_by: string | null;
  review_reason: string | null;

  // Status timestamps
  approved_at: string | null;
  suspended_at: string | null;
  closed_at: string | null;

  // Reference and consent
  reference_no: string | null;
  consent_terms_version: string | null;
  consent_at: string | null;
  consent_ip: string | null;
  consent_whatsapp: boolean;

  // Audit
  version: number | 0;
  updated_at: string | null;
}
