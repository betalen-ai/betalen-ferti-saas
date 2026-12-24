import { CommonModule } from '@angular/common';
import { Component, inject, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BrandService } from '../core/brand.service';
import { ProductService } from '../core/product.service';
import { Brand } from '../models';

@Component({
  selector: 'app-brands-page',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './brands.component.html',
  styleUrls: ['./brands.component.scss'],
})
export class BrandsPageComponent implements OnInit {
  readonly brandService = inject(BrandService);
  private readonly productService = inject(ProductService);

  searchQuery = '';

  ngOnInit(): void {
    // Fetch the global catalog
    this.brandService.refreshBrands();
  }

  get filteredBrands(): Brand[] {
    const q = this.searchQuery.trim().toLowerCase();
    if (!q) return this.brandService.brands();
    
    return this.brandService.brands().filter(b => 
      b.name.toLowerCase().includes(q) || 
      (b.manufacturer && b.manufacturer.toLowerCase().includes(q))
    );
  }

  productCount(brandId: string): number {
    return this.productService.products().filter(p => p.brand_id === brandId).length;
  }

  trackById(_: number, brand: Brand): string { return brand.id; }
}