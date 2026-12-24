
import { CommonModule } from '@angular/common';
import { Component, effect, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { NoticeService } from '../core/notice.service';
import { SettingsService } from '../core/settings.service';
import { TenantService } from '../core/tenant.service';
import { TenantDetails, TenantUpdate } from '../models/tenant.model';

@Component({
  selector: 'app-settings-page',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './settings.component.html',
  styleUrls: ['./settings.component.scss'],
})
export class SettingsPageComponent {
  private readonly settingsService = inject(SettingsService);
  private readonly tenantService = inject(TenantService);
  private readonly notice = inject(NoticeService);

  showForm = false;
  isSaving = false;

  settingsShopName = '';
  settingsGstin = '';
  settingsAddress = '';
  shopTypesText = '';

  taxExclusive = false;
  feedback = '';

  tenantDetails: TenantDetails | null = null;

  constructor() {
    // Load tenant details from API
    this.tenantService.getTenant();

    effect(() => {
      if (this.showForm) return;

      this.syncFromStore();
    });
  }

  private syncFromStore(): void {
    const t = this.tenantService.tenantDetails();

    if (t) {
      this.tenantDetails = { ...t };

      this.settingsShopName = t.name ?? '';
      this.settingsGstin = t.gstin ?? '';
      this.settingsAddress = t.address_line ?? t.address ?? '';

      this.shopTypesText = (t.shop_types ?? []).join(', ');
    }

    const s = this.settingsService.settings()?.values;

    if (s) {
      if (s['address'] !== undefined) {
        this.settingsAddress = String(s['address'] ?? '');
      }

      if (typeof s['tax_exclusive'] === 'boolean') {
        this.taxExclusive = s['tax_exclusive'];
      }
    }
  }

  openEditForm(): void {
    this.syncFromStore();
    this.feedback = '';
    this.showForm = true;
  }

  closeForm(): void {
    this.syncFromStore();
    this.feedback = '';
    this.showForm = false;
  }


  async saveSettings(): Promise<void> {
    this.feedback = '';

    if (!this.settingsShopName.trim()) {
      this.feedback = 'Shop name cannot be empty.';
      return;
    }

    if (!this.tenantDetails?.id) {
      this.feedback = 'Tenant details not found. Please refresh the page.';
      return;
    }

    this.isSaving = true;

    try {
      const t = this.tenantDetails;

      // Send all TenantUpdate fields
      const update: Partial<TenantUpdate> = {
        // Basic details
        name: this.settingsShopName.trim(),
        subdomain: t.subdomain,

        // Business details
        address: this.settingsAddress.trim() || null,
        gstin: this.settingsGstin.trim() || null,
        phone: t.phone,
        logo_url: t.logo_url,
        shop_types: t.shop_types ?? [],
        pan: t.pan,

        // Address details
        address_line: t.address_line,
        village_town: t.village_town,
        mandal_taluk: t.mandal_taluk,
        district: t.district,
        state: t.state,
        pincode: t.pincode,
        latitude: t.latitude != null ? Number(t.latitude) : null,
        longitude: t.longitude != null ? Number(t.longitude) : null,
        // Business experience
        years_in_business: t.years_in_business,
        farmers_served_range: t.farmers_served_range,
        current_system: t.current_system,

        // Referral details
        referral_code: t.referral_code,
        heard_from: t.heard_from,

        // Licences
        fertilizer_licence_no: t.fertilizer_licence_no,
        fertilizer_licence_expiry: t.fertilizer_licence_expiry,

        pesticide_licence_no: t.pesticide_licence_no,
        pesticide_licence_expiry: t.pesticide_licence_expiry,

        seed_licence_no: t.seed_licence_no,
        seed_licence_expiry: t.seed_licence_expiry,

        // Preferences
        language: t.language,
        alternate_mobile: t.alternate_mobile,

        // Consent
        consent_terms_version: t.consent_terms_version,
        consent_whatsapp: t.consent_whatsapp,
      };

      // Update all tenant fields through FastAPI PATCH
      const updatedTenant = await this.tenantService.updateTenant(
        t.id,
        update
      );

      this.tenantDetails = { ...updatedTenant };

      // Save application-level settings separately
      await this.settingsService.saveSettings({
        ...(this.settingsService.settings()?.values ?? {}),
        shop_name: this.settingsShopName.trim(),
        gstin: this.settingsGstin.trim(),
        address: this.settingsAddress.trim(),
        tax_exclusive: this.taxExclusive,
      });

      this.notice.show('Shop profile saved successfully.');
      this.showForm = false;

    } catch (error) {
      console.error('Failed to update tenant:', error);

      this.feedback =
        error instanceof Error
          ? error.message
          : 'Could not save settings. Please try again.';

    } finally {
      this.isSaving = false;
    }
  }

}
