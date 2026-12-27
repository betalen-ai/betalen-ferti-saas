import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CategoryService } from '../core/category.service';
import { ProductService } from '../core/product.service';
import { Category } from '../models';


@Component({
  selector: 'app-categories-page',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './categories.component.html',
  styleUrls: ['./categories.component.scss'],
})
export class CategoriesPageComponent implements OnInit {
  readonly categoryService = inject(CategoryService);
  private readonly productService = inject(ProductService);

  searchQuery = '';
  loading = false;
  feedback = '';

  async ngOnInit(): Promise<void> {
    await this.loadCategories();
  }

  async loadCategories(): Promise<void> {
    this.loading = true;
    try {
      await this.categoryService.refreshCategories();
    } catch (error) {
      console.error('[CategoriesPage] refreshCategories failed:', error);
      this.feedback =
        error instanceof Error ? error.message : 'Could not load categories.';
    } finally {
      this.loading = false;
    }
  }

  get filteredCategories(): Category[] {
    const q = this.searchQuery.trim().toLowerCase();
    const all = this.categoryService.categories();
    if (!q) return all;
    return all.filter(
      c =>
        c.name.toLowerCase().includes(q) ||
        c.product_type.toLowerCase().includes(q),
    );
  }

  productCount(categoryId: string): number {
    return this.productService
      .products()
      .filter(p => p.category_id === categoryId).length;
  }

  /** Human-readable product type label. */
  typeLabel(productType: string): string {
    switch (productType) {
      case 'water_soluble': return 'Water-soluble';
      case 'micronutrient': return 'Micronutrient';
      case 'biofertilizer': return 'Biofertilizer';
      default:
        return productType.charAt(0).toUpperCase() + productType.slice(1);
    }
  }

  trackById(_: number, category: Category): string {
    return category.id;
  }
}