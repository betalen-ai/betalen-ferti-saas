import { CommonModule, DatePipe, DecimalPipe } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { NoticeService } from '../core/notice.service';
import { ProductService } from '../core/product.service';
import { StockService } from '../core/stock.service';
import { Pack, Product, StockLot } from '../models';

interface StockRow {
  product: Product;
  pack: Pack;
  packQty: number;
  baseStock: number;
}

@Component({
  selector: 'app-stock-page',
  standalone: true,
  imports: [CommonModule, FormsModule, DatePipe, DecimalPipe],
  templateUrl: './stock.component.html',
  styleUrls: ['./stock.component.scss'],
})
export class StockPageComponent implements OnInit {
  readonly stockService = inject(StockService);
  readonly productService = inject(ProductService);
  private readonly notice = inject(NoticeService);

  showForm = false;
  stockMode: 'in' | 'adjustment' = 'in';
  stockProductId = '';
  stockPackId = '';
  stockLotId = '';
  stockQuantity = 1;
  stockCost = 0;
  stockSupplier = '';
  stockBatch = '';
  stockExpiry = '';
  stockReason = '';
  feedback = '';

  stockSearch = '';
  ledgerSearch = '';

  async ngOnInit(): Promise<void> {
    try {
      await Promise.all([
        this.productService.refreshProducts?.() ?? Promise.resolve(),
        this.stockService.refreshStockLots?.() ?? Promise.resolve(),
        this.stockService.refreshStockLedger?.() ?? Promise.resolve(),
      ]);
    } catch (error) {
      console.error('[StockPage] load failed:', error);
    }
  }

  activeProducts(): Product[] { return this.productService.products().filter(p => p.active); }
  selectedStockProduct(): Product | undefined { return this.productService.product(this.stockProductId); }

  lotsForSelectedPack(): StockLot[] {
    return this.stockService.stockLots().filter(lot => lot.pack_id === this.stockPackId);
  }

  packLabel(pack: Pack): string { return `${pack.size} ${pack.size_unit}`; }

  baseUnitOf(product: Product): string {
    if (product.unit_type === 'Liquid' || product.unit_type === 'L') return 'L';
    if (product.unit_type === 'Item' || product.unit_type === 'piece') return 'piece';
    return 'kg';
  }

  // ---------------------------------------------------------------------------
  // Filtered lists
  // ---------------------------------------------------------------------------

  /** Flatten products → pack rows, then apply the search filter. */
  allStockRows(): StockRow[] {
    const rows: StockRow[] = [];
    for (const product of this.productService.products()) {
      for (const pack of product.packs) {
        rows.push({
          product,
          pack,
          packQty: this.productService.stockInPacks(product, pack),
          baseStock: product.stockBase?.[pack.id] ?? 0,
        });
      }
    }
    return rows;
  }

  filteredStock(): StockRow[] {
    const q = this.stockSearch.trim().toLowerCase();
    const rows = this.allStockRows();
    if (!q) return rows;

    return rows.filter(({ product, pack, packQty, baseStock }) => {
      const haystack = [
        product.name,
        product.grade ?? '',
        product.hsn ?? '',
        `${pack.size} ${pack.size_unit}`,
        String(packQty),
        String(baseStock),
        String(product.low_stock_level),
      ]
        .join(' ')
        .toLowerCase();
      return haystack.includes(q);
    });
  }

  filteredLedger() {
    const q = this.ledgerSearch.trim().toLowerCase();
    const list = this.stockService.stockLedger();
    if (!q) return list;
    return list.filter(entry => {
      const haystack = [
        entry.productName,
        entry.type,
        entry.batchNo ?? '',
        entry.reason ?? '',
        String(entry.quantityBase),
        String(entry.balanceBase),
        entry.date ?? '',
      ]
        .join(' ')
        .toLowerCase();
      return haystack.includes(q);
    });
  }

  /** Ledger ribbon: green for IN, red for ADJUSTMENT/OUT. */
  entryRibbonClass(entry: { type: string }): string {
    const t = (entry.type ?? '').toLowerCase();
    return t.includes('in') ? 'active-ribbon' : 'inactive-ribbon';
  }

  entryRibbonLabel(entry: { type: string }): string {
    return (entry.type ?? '').toUpperCase();
  }

  // ---------------------------------------------------------------------------
  // Form
  // ---------------------------------------------------------------------------

  openStockForm(): void {
    this.resetStockForm();
    this.showForm = true;
  }

  closeForm(): void {
    this.resetStockForm();
    this.showForm = false;
  }

  resetStockForm(): void {
    this.stockMode = 'in';
    this.stockProductId = '';
    this.stockPackId = '';
    this.stockLotId = '';
    this.stockQuantity = 1;
    this.stockCost = 0;
    this.stockSupplier = '';
    this.stockBatch = '';
    this.stockExpiry = '';
    this.stockReason = '';
    this.feedback = '';
  }

  syncStockPack(): void {
    this.stockPackId = this.selectedStockProduct()?.packs?.[0]?.id ?? '';
    this.syncStockLot();
  }

  syncStockLot(): void {
    this.stockLotId = this.lotsForSelectedPack()[0]?.id ?? '';
  }

  async recordStock(): Promise<void> {
    this.feedback = '';
    try {
      const product = this.selectedStockProduct();
      const pack = product?.packs?.find(p => p.id === this.stockPackId);
      if (!product || !pack) throw new Error('Choose a product and pack.');

      const quantityBase = this.stockQuantity * pack.size_in_base_unit;
      if (this.stockMode === 'in') {
        await this.stockService.stockIn(
          this.stockPackId, quantityBase, this.stockSupplier, this.stockBatch, this.stockExpiry, this.stockCost
        );
      } else {
        if (!this.stockLotId) throw new Error('Choose a stock lot to adjust.');
        const wouldGoNegative = (product.stockBase?.[pack.id] ?? 0) + quantityBase < 0;
        if (wouldGoNegative && !confirm('This adjustment will create negative stock. Confirm to continue.')) {
          return;
        }
        await this.stockService.adjustStock(this.stockLotId, quantityBase, this.stockReason);
      }
      this.notice.show('Stock movement recorded.');
      this.closeForm();
    } catch (error) {
      this.feedback = error instanceof Error ? error.message : 'Could not record stock movement.';
    }
  }

  trackById(_: number, item: { id: string }): string { return item.id; }
  trackByRow(_: number, row: StockRow): string { return `${row.product.id}:${row.pack.id}`; }
}