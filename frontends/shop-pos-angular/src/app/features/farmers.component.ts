import { CommonModule, CurrencyPipe, DatePipe } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterLink } from '@angular/router';
import { BillService } from '../core/bill.service';
import { FarmerService } from '../core/farmer.service';
import { KhataService } from '../core/khata.service';
import { NoticeService } from '../core/notice.service';
import { SeasonService } from '../core/season.service';
import { Farmer } from '../models';

@Component({
  selector: 'app-farmers-page',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink, CurrencyPipe, DatePipe],
  templateUrl: './farmers.component.html',
  styleUrls: ['./farmers.component.scss'],
})
export class FarmersPageComponent implements OnInit {
  readonly farmerService = inject(FarmerService);
  readonly khataService = inject(KhataService);
  private readonly billService = inject(BillService);
  private readonly seasonService = inject(SeasonService);
  private readonly notice = inject(NoticeService);

  showForm = false;
  farmerName = '';
  farmerMobile = '';
  farmerVillage = '';
  farmerAddress = '';
  farmerLand: number | null = null;
  farmerCreditLimit: number | null = null;
  farmerOpening = 0;
  farmerNotes = '';
  farmerSearch = '';
  feedback = '';

  async ngOnInit(): Promise<void> {
    try {
      await Promise.all([
        this.farmerService.refreshFarmers?.() ?? Promise.resolve(),
        this.seasonService.refreshSeasons?.() ?? Promise.resolve(),
        this.billService.refreshBills?.() ?? Promise.resolve(),
      ]);
    } catch (error) {
      console.error('[FarmersPage] load failed:', error);
    }
  }

  get validMobile(): boolean {
    return /^[6-9]\d{9}$/.test(this.farmerMobile.trim());
  }

  get duplicateMobile(): boolean {
    const mobile = this.farmerMobile.trim();
    return !!mobile && this.farmerService.farmers().some(f => f.mobile === mobile);
  }

  get canSaveFarmer(): boolean {
    return !!this.farmerName.trim() && this.validMobile && !this.duplicateMobile;
  }

  openAddForm(): void {
    this.resetFarmerForm();
    this.showForm = true;
  }

  closeForm(): void {
    this.resetFarmerForm();
    this.showForm = false;
  }

  resetFarmerForm(): void {
    this.farmerName = '';
    this.farmerMobile = '';
    this.farmerVillage = '';
    this.farmerAddress = '';
    this.farmerLand = null;
    this.farmerCreditLimit = null;
    this.farmerOpening = 0;
    this.farmerNotes = '';
    this.feedback = '';
  }

  async saveFarmer(): Promise<void> {
    this.feedback = '';
    try {
      if (!this.farmerName.trim() || !this.validMobile) {
        throw new Error('Enter a farmer name and valid 10-digit mobile number.');
      }
      await this.farmerService.addFarmer({
        name: this.farmerName.trim(),
        mobile: this.farmerMobile.trim(),
        village: this.farmerVillage.trim() || null,
        address: this.farmerAddress.trim() || null,
        opening_balance: this.farmerOpening,
        active: true,
      });
      this.closeForm();
      this.notice.show('Farmer added.');
    } catch (error) {
      this.feedback = error instanceof Error ? error.message : 'Could not add farmer.';
    }
  }

  filteredFarmers(): Farmer[] {
    const q = this.farmerSearch.trim().toLowerCase();
    const list = this.farmerService.farmers();
    if (!q) return list;

    return list.filter(farmer => {
      const outstanding = this.khataService.farmerBalance(farmer.id);
      const overdue = this.farmerOverdue(farmer.id);
      const haystack = [
        farmer.name,
        farmer.mobile,
        farmer.village ?? '',
        farmer.address ?? '',
        String(outstanding),
        outstanding > 0 ? 'dues outstanding' : 'no dues',
        farmer.lastBillDate ?? '',
        overdue ? 'overdue' : '',
      ]
        .join(' ')
        .toLowerCase();
      return haystack.includes(q);
    });
  }

  farmerOverdue(farmerId: string): boolean {
    const grace = Math.max(0, ...this.seasonService.seasons().map(s => s.grace_days));
    const cutoff = new Date();
    cutoff.setDate(cutoff.getDate() - grace);
    return this.billService.bills().some(
      b => b.farmer_id === farmerId && b.balance > 0 && !!b.due_date && new Date(`${b.due_date}T00:00:00`) < cutoff
    );
  }

  /** Green ribbon = no dues, Red ribbon = has outstanding balance. */
  farmerRibbonClass(farmer: Farmer): string {
    return this.khataService.farmerBalance(farmer.id) > 0
      ? 'inactive-ribbon'
      : 'active-ribbon';
  }

  farmerRibbonLabel(farmer: Farmer): string {
    return this.khataService.farmerBalance(farmer.id) > 0 ? 'DUE' : 'CLEAR';
  }

  trackById(_: number, farmer: Farmer): string { return farmer.id; }
}