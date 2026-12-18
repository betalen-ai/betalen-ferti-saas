
import { Injectable, computed, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';

import { ApiService } from './api.service';
import { SubscriptionService } from './subscription.service';
import { Tenant, TenantDetails, TenantUpdate } from '../models/tenant.model';

@Injectable({ providedIn: 'root' })
export class TenantService {
  private readonly api = inject(ApiService);
  private readonly subscription = inject(SubscriptionService);

  readonly tenant = signal<Tenant | null>(null);
  readonly tenantDetails = signal<TenantDetails | null>(null);

  readonly name = computed(() => this.tenant()?.name ?? '');

  /** Plan label comes from the live subscription. */
  readonly planLabel = computed(() => {
    switch (this.subscription.status()) {
      case 'TRIAL': return 'Free trial';
      case 'ACTIVE': return 'Subscribed';
      case 'GRACE': return 'Renewal due';
      case 'EXPIRED': return 'Expired';
      default: return '';
    }
  });

  /**
   * GET /tenants/me
   * Loads the complete tenant response and updates both signals.
   */
  getTenant(): void {
    this.api.get<TenantDetails>('/tenants/me').subscribe({
      next: t => {
        this.tenantDetails.set(t);

        this.tenant.set({
          id: t.id,
          name: t.name ?? '',
          gstin: t.gstin ?? '',
          status: t.status
        });
      },
      error: error => {
        console.error('Failed to load tenant details:', error);
      }
    });
  }

  /**
   * Existing load method retained for compatibility.
   */
  load(): void {
    this.getTenant();
  }

  /**
   * Updates tenant using FastAPI PATCH endpoint.
   * Returns the updated tenant response.
   */
  async updateTenant(
    tenant_id: string,
    update: Partial<TenantUpdate>
  ): Promise<TenantDetails> {

    const t = await firstValueFrom(
      this.api.patch<TenantDetails>(
        `/tenants/${tenant_id}`,
        update
      )
    );

    // Update complete tenant details
    this.tenantDetails.set(t);

    // Update header tenant information
    this.tenant.set({
      id: t.id,
      name: t.name ?? '',
      gstin: t.gstin ?? '',
      status: t.status
    });

    return t;
  }

  /**
   * Updates tenant name locally.
   */
  updateName(name: string): void {
    const t = this.tenant();

    if (t && name.trim()) {
      this.tenant.set({
        ...t,
        name: name.trim()
      });
    }
  }

  /**
   * Clears tenant information.
   */
  reset(): void {
    this.tenant.set(null);
    this.tenantDetails.set(null);
  }
}
