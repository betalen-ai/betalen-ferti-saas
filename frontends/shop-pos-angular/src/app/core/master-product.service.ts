import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { ApiService } from './api.service';
import { PageQuery, SHOP_API_BASE } from './shop-api.helper';
import {
  MasterProduct,
  MasterProductCreate,
  MasterProductUpdate,
} from '../models/master-product.model';

@Injectable({ providedIn: 'root' })
export class MasterProductService {
  private api = inject(ApiService);
  readonly masterProducts = signal<MasterProduct[]>([]);

  async refreshMasterProducts(query: PageQuery = {}): Promise<MasterProduct[]> {
    const params = new URLSearchParams();
    if (query.limit) params.set('limit', String(query.limit));
    if (query.offset) params.set('offset', String(query.offset));
    if (query.q) params.set('q', query.q);
    if (query.include_inactive) params.set('include_inactive', String(query.include_inactive));

    const qs = params.toString();
    const url = qs
      ? `${SHOP_API_BASE}/master-products?${qs}`
      : `${SHOP_API_BASE}/master-products`;

    const rows = await firstValueFrom(this.api.get<MasterProduct[]>(url));
    this.masterProducts.set(rows);
    return rows;
  }

  async addMasterProduct(
    name: string,
    grade: string,
    hsn: string,
    localNames = '',
  ): Promise<MasterProduct> {
    if (!name.trim()) throw new Error('Enter a product name.');
    const payload: MasterProductCreate = {
      name: name.trim(),
      grade: grade.trim(),
      hsn: hsn.trim(),
      local_names: localNames.trim(),
      active: true,
    };
    const created = await firstValueFrom(
      this.api.post<MasterProduct>(`${SHOP_API_BASE}/master-products`, payload),
    );
    this.masterProducts.update(items => [...items, created]);
    return created;
  }

  async updateMasterProduct(
    id: string,
    name: string,
    grade: string,
    hsn: string,
    localNames = '',
  ): Promise<MasterProduct> {
    const payload: MasterProductUpdate = {
      name: name.trim(),
      grade: grade.trim(),
      hsn: hsn.trim(),
      local_names: localNames.trim(),
    };
    const updated = await firstValueFrom(
      this.api.patch<MasterProduct>(`${SHOP_API_BASE}/master-products/${id}`, payload),
    );
    this.masterProducts.update(items => items.map(mp => (mp.id === id ? updated : mp)));
    return updated;
  }

  async deactivateMasterProduct(id: string): Promise<void> {
    const payload: MasterProductUpdate = { active: false };
    const updated = await firstValueFrom(
      this.api.patch<MasterProduct>(`${SHOP_API_BASE}/master-products/${id}`, payload),
    );
    this.masterProducts.update(items => items.map(mp => (mp.id === id ? updated : mp)));
  }

  findById(id: string): MasterProduct | undefined {
    return this.masterProducts().find(mp => mp.id === id);
  }

  reset(): void {
    this.masterProducts.set([]);
  }
}