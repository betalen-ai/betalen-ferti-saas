import { CommonModule, CurrencyPipe, DatePipe } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { SeasonService } from '../core/season.service';
import { Season } from '../models';

type SeasonStatus = 'active' | 'past' | 'upcoming';

@Component({
  selector: 'app-seasons-page',
  standalone: true,
  imports: [CommonModule, FormsModule, CurrencyPipe, DatePipe],
  templateUrl: './seasons.component.html',
  styleUrls: ['./seasons.component.scss'],
})
export class SeasonsPageComponent implements OnInit {
  readonly seasonService = inject(SeasonService);

  searchQuery = '';
  feedback = '';
  loading = false;

  async ngOnInit(): Promise<void> {
    await this.loadSeasons();
  }

  async loadSeasons(): Promise<void> {
    this.loading = true;
    this.feedback = '';
    try {
      await this.seasonService.refreshSeasons();
    } catch (error) {
      console.error('[SeasonsPage] refreshSeasons failed:', error);
      this.feedback =
        error instanceof Error ? error.message : 'Could not load seasons.';
    } finally {
      this.loading = false;
    }
  }

  /** Classify a season as active / past / upcoming based on today's date. */
  getSeasonStatus(season: Season): SeasonStatus {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const start = new Date(season.start_date);
    const end = new Date(season.end_date);
    end.setHours(23, 59, 59, 999);

    if (end < today) return 'past';
    if (start > today) return 'upcoming';
    return 'active';
  }

  statusLabel(season: Season): string {
    const s = this.getSeasonStatus(season);
    return s === 'active' ? 'ACTIVE' : s === 'past' ? 'PAST' : 'UPCOMING';
  }

  statusRibbonClass(season: Season): string {
    const s = this.getSeasonStatus(season);
    return s === 'active' ? 'active-ribbon' : s === 'past' ? 'past-ribbon' : 'upcoming-ribbon';
  }

  filteredSeasons(): Season[] {
    const q = this.searchQuery.trim().toLowerCase();
    const list = this.seasonService.seasons();
    if (!q) return list;

    return list.filter(season => {
      const haystack = [
        season.name,
        season.start_date,
        season.end_date,
        season.due_date ?? '',
        String(season.default_cash_discount),
        String(season.default_credit_interest_per_month),
        String(season.grace_days),
        String(season.late_interest_per_day),
        this.getSeasonStatus(season),
      ]
        .join(' ')
        .toLowerCase();
      return haystack.includes(q);
    });
  }

  trackById(_: number, season: Season): string { return season.id; }
}