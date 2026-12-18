import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { ApiService } from './api.service';
import { PageQuery, SHOP_API_BASE } from './shop-api.helper';
import { Brand, BrandCreate, BrandUpdate } from '../models/brand.model';

@Injectable({ providedIn: 'root' })
export class BrandService {
  private api = inject(ApiService);
  readonly brands = signal<Brand[]>([]);

  async refreshBrands(query: PageQuery = {}): Promise<Brand[]> {
    // 1. Build query params manually to exclude tenant_id
    const params = new URLSearchParams();
    if (query.limit) params.set('limit', String(query.limit));
    if (query.offset) params.set('offset', String(query.offset));
    if (query.q) params.set('q', query.q);
    if (query.search) params.set('q', query.search); // handle both 'q' and 'search'
    if (query.include_inactive) params.set('include_inactive', String(query.include_inactive));

    const qs = params.toString();
    const url = qs ? `${SHOP_API_BASE}/brands?${qs}` : `${SHOP_API_BASE}/brands`;

    // 2. Fetch without tenant_id
    const rows = await firstValueFrom(this.api.get<Brand[]>(url));
    this.brands.set(rows);
    return rows;
  }

  async addBrand(name: string, manufacturer: string, notes: string): Promise<Brand> {
    if (!name.trim()) throw new Error('Enter a brand name.');

    const payload: BrandCreate = {
      name: name.trim(),
      manufacturer: manufacturer.trim(),
      notes: notes.trim(),
      active: true,
    };

    const created = await firstValueFrom(this.api.post<Brand>(`${SHOP_API_BASE}/brands`, payload));
    this.brands.update(items => [...items, created]);
    return created;
  }

  async updateBrand(id: string, name: string, manufacturer: string, notes: string): Promise<Brand> {
    const payload: BrandUpdate = {
      name: name.trim(),
      manufacturer: manufacturer.trim(),
      notes: notes.trim(),
    };

    const updated = await firstValueFrom(this.api.patch<Brand>(`${SHOP_API_BASE}/brands/${id}`, payload));
    this.brands.update(items => items.map(b => b.id === id ? updated : b));
    return updated;
  }

  async deactivateBrand(id: string): Promise<void> {
    const payload: BrandUpdate = { active: false };

    const updated = await firstValueFrom(
      this.api.patch<Brand>(`${SHOP_API_BASE}/brands/${id}`, payload)
    );
    this.brands.update(items => items.map(b => b.id === id ? updated : b));
  }

  brandName(id: string): string {
    return this.brands().find(item => item.id === id)?.name ?? 'Unknown brand';
  }

  reset(): void {
    this.brands.set([]);
  }
}