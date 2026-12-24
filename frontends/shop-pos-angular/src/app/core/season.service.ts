import { Injectable, inject, signal } from '@angular/core';
import { firstValueFrom } from 'rxjs';
import { ApiService } from './api.service';
import { PageQuery, SHOP_API_BASE } from './shop-api.helper';
import { Season, SeasonCreate, SeasonUpdate } from '../models';

@Injectable({ providedIn: 'root' })
export class SeasonService {
  private api = inject(ApiService);

  readonly seasons = signal<Season[]>([]);

  async refreshSeasons(query: PageQuery = {}): Promise<Season[]> {
    // Build query params manually (no tenant_id)
    const params = new URLSearchParams();
    if (query.limit) params.set('limit', String(query.limit));
    if (query.offset) params.set('offset', String(query.offset));
    if (query.q) params.set('q', query.q);
    if (query.search) params.set('q', query.search);

    const qs = params.toString();
    const url = qs
      ? `${SHOP_API_BASE}/seasons?${qs}`
      : `${SHOP_API_BASE}/seasons`;

    const rows = await firstValueFrom(this.api.get<Season[]>(url));
    this.seasons.set(rows);
    return rows;
  }

  async addSeason(input: SeasonCreate): Promise<Season> {
    const created = await firstValueFrom(
      this.api.post<Season>(`${SHOP_API_BASE}/seasons`, input)
    );
    this.seasons.update(items => [...items, created]);
    return created;
  }

  async updateSeason(id: string, input: SeasonUpdate): Promise<Season> {
    const updated = await firstValueFrom(
      this.api.patch<Season>(`${SHOP_API_BASE}/seasons/${id}`, input)
    );
    this.seasons.update(items => items.map(s => (s.id === id ? updated : s)));
    return updated;
  }

  async deactivateSeason(id: string): Promise<void> {
    await firstValueFrom(
      this.api.delete<void>(`${SHOP_API_BASE}/seasons/${id}`)
    );
    this.seasons.update(items => items.filter(s => s.id !== id));
  }

  reset(): void {
    this.seasons.set([]);
  }
}