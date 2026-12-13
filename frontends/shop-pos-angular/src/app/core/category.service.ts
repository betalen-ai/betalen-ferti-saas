import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { ApiService } from './api.service';
import { PageQuery, SHOP_API_BASE } from './shop-api.helper';
import { Category, CategoryCreate, CategoryUpdate, ProductType } from '../models';

@Injectable({ providedIn: 'root' })
export class CategoryService {
  private api = inject(ApiService);
  readonly categories = signal<Category[]>([]);

  async refreshCategories(query: PageQuery = {}): Promise<Category[]> {
    // 1. Build query params manually to exclude tenant_id
    const params = new URLSearchParams();
    if (query.limit) params.set('limit', String(query.limit));
    if (query.offset) params.set('offset', String(query.offset));
    if (query.q) params.set('q', query.q);
    if (query.search) params.set('q', query.search);
    if (query.include_inactive) params.set('include_inactive', String(query.include_inactive));

    const qs = params.toString();
    const url = qs ? `${SHOP_API_BASE}/categories?${qs}` : `${SHOP_API_BASE}/categories`;

    // 2. Fetch without tenant_id
    const rows = await firstValueFrom(this.api.get<Category[]>(url));
    this.categories.set(rows);
    return rows;
  }

  async addCategory(name: string, productType: ProductType, _gstPercent: number): Promise<Category> {
    if (!name.trim()) throw new Error('Enter a category name.');

    const payload: CategoryCreate = {
      name: name.trim(),
      product_type: productType,
      active: true,
    };

    const created = await firstValueFrom(
      this.api.post<Category>(`${SHOP_API_BASE}/categories`, payload)
    );
    this.categories.update(items => [...items, created]);
    return created;
  }

  async updateCategory(id: string, name: string, productType: ProductType, _gstPercent: number): Promise<Category> {
    if (!name.trim()) throw new Error('Enter a category name.');

    const payload: CategoryUpdate = {
      name: name.trim(),
      product_type: productType,
    };

    const updated = await firstValueFrom(
      this.api.patch<Category>(`${SHOP_API_BASE}/categories/${id}`, payload)
    );
    this.categories.update(items => items.map(c => (c.id === id ? updated : c)));
    return updated;
  }

  async deactivateCategory(id: string): Promise<void> {
    const payload: CategoryUpdate = { active: false };

    const updated = await firstValueFrom(
      this.api.patch<Category>(`${SHOP_API_BASE}/categories/${id}`, payload)
    );
    this.categories.update(items => items.map(c => (c.id === id ? updated : c)));
  }

  categoryName(id: string): string {
    return this.categories().find(item => item.id === id)?.name ?? 'Uncategorised';
  }

  reset(): void {
    this.categories.set([]);
  }
}