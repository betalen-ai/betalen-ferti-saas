import { CommonModule, CurrencyPipe, DecimalPipe } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router, RouterModule } from '@angular/router';
import { BrandService } from '../core/brand.service';
import { CategoryService } from '../core/category.service';
import { MasterProductService } from '../core/master-product.service';
import { NoticeService } from '../core/notice.service';
import { ProductService } from '../core/product.service';
import {
  Pack,
  PackUnit,
  Product,
  ProductCreate,
  ProductPackInput,
  ProductType,
} from '../models';

interface DraftPack {
  label: string;
  size: number;
  unit: PackUnit;
  mrp: number;
  cashPrice: number;
  creditPrice: number;
  looseAllowed: boolean;
}

@Component({
  selector: 'app-products-page',
  standalone: true,
  imports: [CommonModule, FormsModule, CurrencyPipe, DecimalPipe, RouterModule],
  templateUrl: './products.component.html',
  styleUrls: ['./products.component.scss'],
})
export class ProductsPageComponent implements OnInit {
  readonly productService = inject(ProductService);
  readonly brandService = inject(BrandService);
  readonly categoryService = inject(CategoryService);
  readonly masterProductService = inject(MasterProductService);
  private readonly notice = inject(NoticeService);
  private readonly router = inject(Router);

  activeView: 'grid' | 'product' = 'grid';

  // ---- Product form state ----
  masterProductId = '';
  productName = '';
  editingProductId = '';
  productBrand = '';
  productCategory = '';
  productType: ProductType = 'Solid';
  productGrade = '';
  productHsn = '';
  productGst = 5;
  productLowStock = 100;
  draftPacks: DraftPack[] = [this.newPack()];

  // ---- Catalog search (single global search) ----
  catalogSearch = '';
  feedback = '';

  referenceLoading = false;

  // ---------------------------------------------------------------------------
  // Lifecycle
  // ---------------------------------------------------------------------------

  async ngOnInit(): Promise<void> {
    await this.loadReferenceData();
  }

  async loadReferenceData(): Promise<void> {
    this.referenceLoading = true;
    try {
      await Promise.all([
        this.brandService.refreshBrands(),
        this.categoryService.refreshCategories(),
        this.masterProductService.refreshMasterProducts(),
        this.productService.refreshProducts(),
      ]);
    } catch (error) {
      console.error('[ProductsPage] loadReferenceData failed:', error);
      this.feedback =
        error instanceof Error ? error.message : 'Could not load reference data.';
    } finally {
      this.referenceLoading = false;
    }
  }

  // ---------------------------------------------------------------------------
  // Derived lists
  // ---------------------------------------------------------------------------

  get baseUnit(): 'kg' | 'L' | 'piece' {
    return this.productType === 'Liquid' ? 'L' : this.productType === 'Item' ? 'piece' : 'kg';
  }

  activeBrands() {
    return this.brandService.brands().filter(b => b.active);
  }

  activeCategories() {
    return this.categoryService.categories().filter(c => c.active);
  }

  allowedUnits(): PackUnit[] {
    return this.productType === 'Liquid'
      ? ['ml', 'L']
      : this.productType === 'Item'
        ? ['piece', 'set']
        : ['g', 'kg', 'bag'];
  }

  baseUnitOf(product: Product): string {
    if (product.unit_type === 'Liquid' || product.unit_type === 'L') return 'L';
    if (product.unit_type === 'Item' || product.unit_type === 'piece') return 'piece';
    return 'kg';
  }

  packLabel(pack: Pack): string {
    return `${pack.size} ${pack.size_unit}`;
  }

  packSummary(product: Product): string {
    return product.packs.map(p => this.packLabel(p)).join(', ');
  }

  masterProductLabel(mp: { name: string; local_names: string }): string {
    return mp.local_names ? `${mp.name} — ${mp.local_names}` : mp.name;
  }

  // ---------------------------------------------------------------------------
  // View navigation
  // ---------------------------------------------------------------------------

  openAddProduct(): void {
    this.resetProductForm();
    this.activeView = 'product';
  }

  closeForm(): void {
    this.resetProductForm();
    this.feedback = '';
    this.activeView = 'grid';
  }

  // ---------------------------------------------------------------------------
  // Master product picker
  // ---------------------------------------------------------------------------

  onMasterProductPicked(id: string): void {
    this.masterProductId = id;
    if (!id) return;
    const mp = this.masterProductService.findById(id);
    if (!mp) return;
    this.productName = mp.name;
    this.productGrade = mp.grade ?? '';
    this.productHsn = mp.hsn ?? '';
  }

  // ---------------------------------------------------------------------------
  // Product form
  // ---------------------------------------------------------------------------

  syncProductType(): void {
    const category = this.categoryService.categories().find(c => c.id === this.productCategory);
    if (category) this.productType = (category.product_type as ProductType) || 'Solid';
    this.draftPacks = this.draftPacks.map(pack => ({ ...pack, unit: this.allowedUnits()[0] }));
  }

  addDraftPack(): void {
    this.draftPacks.push(this.newPack());
  }

  removeDraftPack(index: number): void {
    this.draftPacks.splice(index, 1);
  }

  async saveProduct(): Promise<void> {
    this.feedback = '';
    try {
      if (!this.productName.trim() || !this.productBrand || !this.productCategory) {
        throw new Error('Enter a product name and choose its brand and category.');
      }
      if (this.draftPacks.some(p => p.size <= 0 || p.mrp < 0)) {
        throw new Error('Each pack needs a size greater than zero and a valid MRP.');
      }
      const packInputs: ProductPackInput[] = this.draftPacks.map(p => ({ ...p }));
      const input: ProductCreate = {
        name: this.productName.trim(),
        brand_id: this.productBrand,
        category_id: this.productCategory,
        unit_type: this.productType,
        grade: this.productGrade.trim() || null,
        hsn: this.productHsn.trim() || null,
        gst_rate: this.productGst,
        low_stock_level: Math.max(0, this.productLowStock),
        active: true,
      };
      if (this.editingProductId) {
        await this.productService.updateProduct(this.editingProductId, input, packInputs);
        this.notice.show('Product updated.');
      } else {
        await this.productService.addProduct(input, packInputs);
        this.notice.show('Product saved with its pack sizes.');
      }
      this.closeForm();
    } catch (error) {
      this.feedback = error instanceof Error ? error.message : 'Could not save product.';
    }
  }

  editProduct(product: Product): void {
    this.editingProductId = product.id;
    this.productName = product.name;
    this.productBrand = product.brand_id ?? '';
    this.productCategory = product.category_id ?? '';
    this.productType = (product.unit_type as ProductType) || 'Solid';
    this.productGrade = product.grade ?? '';
    this.productHsn = product.hsn ?? '';
    this.productGst = product.gst_rate;
    this.productLowStock = product.low_stock_level;

    const match = this.masterProductService.masterProducts().find(mp =>
      mp.name === product.name &&
      (mp.grade ?? '') === (product.grade ?? '') &&
      (mp.hsn ?? '') === (product.hsn ?? '')
    );
    this.masterProductId = match?.id ?? '';

    this.draftPacks = product.packs.length
      ? product.packs.map(p => ({
        label: this.packLabel(p),
        size: p.size,
        unit: p.size_unit as PackUnit,
        mrp: p.mrp,
        cashPrice: p.cash_price,
        creditPrice: p.credit_price,
        looseAllowed: p.allow_loose_sale,
      }))
      : [this.newPack()];
    this.feedback = '';
    this.activeView = 'product';
  }

  resetProductForm(): void {
    this.masterProductId = '';
    this.editingProductId = '';
    this.productName = '';
    this.productBrand = '';
    this.productCategory = '';
    this.productType = 'Solid';
    this.productGrade = '';
    this.productHsn = '';
    this.productGst = 5;
    this.productLowStock = 100;
    this.draftPacks = [this.newPack()];
    this.feedback = '';
  }

  async deactivateProduct(id: string): Promise<void> {
    if (confirm('Deactivate this product? It will no longer appear in sales.')) {
      try {
        await this.productService.deactivateProduct(id);
        this.notice.show('Product deactivated.');
      } catch (error) {
        this.feedback =
          error instanceof Error ? error.message : 'Could not deactivate product.';
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Catalog — single global search
  // ---------------------------------------------------------------------------

  filteredProducts(): Product[] {
    const q = this.catalogSearch.trim().toLowerCase();
    const list = this.productService.products();
    if (!q) return list;

    return list.filter(product => {
      const haystack = [
        product.name,
        product.grade ?? '',
        product.hsn ?? '',
        product.unit_type,
        this.brandService.brandName(product.brand_id ?? ''),
        this.categoryService.categoryName(product.category_id ?? ''),
        ...product.packs.map(p => `${p.size} ${p.size_unit}`),
      ]
        .join(' ')
        .toLowerCase();
      return haystack.includes(q);
    });
  }

  trackById(_: number, item: { id: string }): string {
    return item.id;
  }

  trackPackById(_: number, pack: Pack): string {
    return pack.id;
  }

  private newPack(): DraftPack {
    return {
      label: '',
      size: 1,
      unit: this.allowedUnits()[0],
      mrp: 0,
      cashPrice: 0,
      creditPrice: 0,
      looseAllowed: false,
    };
  }
}