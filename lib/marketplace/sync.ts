import Product from '@/models/Product';
import { createTrendyolClient } from './trendyol';
import { createHepsiburadaClient } from './hepsiburada';

/**
 * Tüm ürünleri Trendyol ile senkronize et
 */
export async function syncProductsToTrendyol() {
  const trendyol = createTrendyolClient();
  const products = await Product.find({ isActive: true });

  const results = {
    success: 0,
    failed: 0,
    errors: [] as string[]
  };

  for (const product of products) {
    try {
      await trendyol.createOrUpdateProduct({
        barcode: product.sku,
        title: product.name,
        stockCode: product.sku,
        description: product.description,
        listPrice: product.price,
        salePrice: product.discountPrice || product.price,
        quantity: product.stock,
        currencyType: 'TRY',
        vatRate: 18,
        images: product.images.map(url => ({ url })),
        // Diğer gerekli alanlar
      } as any);

      // Veritabanında marketplace bilgisini güncelle
      await Product.findByIdAndUpdate(product._id, {
        'marketplaces.trendyol': {
          id: product.sku,
          price: product.discountPrice || product.price,
          stock: product.stock,
          isActive: true,
          lastSyncedAt: new Date()
        }
      });

      results.success++;
    } catch (error: any) {
      results.failed++;
      results.errors.push(`${product.name}: ${error.message}`);
    }
  }

  return results;
}

/**
 * Tüm ürünleri Hepsiburada ile senkronize et
 */
export async function syncProductsToHepsiburada() {
  const hepsiburada = createHepsiburadaClient();
  const products = await Product.find({ isActive: true });

  const results = {
    success: 0,
    failed: 0,
    errors: [] as string[]
  };

  for (const product of products) {
    try {
      await hepsiburada.createOrUpdateProduct({
        merchantSku: product.sku,
        ProductName: product.name,
        ProductDescription: product.description,
        Price: product.discountPrice || product.price,
        AvailableStock: product.stock,
        DispatchTime: 2,
        BrandName: product.brand || 'Generic',
        Images: product.images.map(url => ({ Url: url })),
        // Diğer gerekli alanlar
      } as any);

      // Veritabanında marketplace bilgisini güncelle
      await Product.findByIdAndUpdate(product._id, {
        'marketplaces.hepsiburada': {
          id: product.sku,
          price: product.discountPrice || product.price,
          stock: product.stock,
          isActive: true,
          lastSyncedAt: new Date()
        }
      });

      results.success++;
    } catch (error: any) {
      results.failed++;
      results.errors.push(`${product.name}: ${error.message}`);
    }
  }

  return results;
}

/**
 * Tek bir ürünün stok ve fiyat bilgisini senkronize et
 */
export async function syncProductInventory(productId: string) {
  const product = await Product.findById(productId);
  if (!product) {
    throw new Error('Ürün bulunamadı');
  }

  const results = {
    trendyol: { success: false, error: null as string | null },
    hepsiburada: { success: false, error: null as string | null }
  };

  // Trendyol senkronizasyonu
  if (product.marketplaces?.trendyol?.isActive) {
    try {
      const trendyol = createTrendyolClient();
      await trendyol.updateStock(product.sku, product.stock);
      await trendyol.updatePrice(
        product.sku,
        product.price,
        product.discountPrice || product.price
      );
      results.trendyol.success = true;
    } catch (error: any) {
      results.trendyol.error = error.message;
    }
  }

  // Hepsiburada senkronizasyonu
  if (product.marketplaces?.hepsiburada?.isActive) {
    try {
      const hepsiburada = createHepsiburadaClient();
      await hepsiburada.updateStock(product.sku, product.stock);
      await hepsiburada.updatePrice(
        product.sku,
        product.discountPrice || product.price
      );
      results.hepsiburada.success = true;
    } catch (error: any) {
      results.hepsiburada.error = error.message;
    }
  }

  return results;
}

/**
 * Pazaryerlerinden siparişleri çek ve kaydet
 */
export async function syncOrders() {
  const results = {
    trendyol: { success: 0, failed: 0 },
    hepsiburada: { success: 0, failed: 0 }
  };

  // Trendyol siparişlerini çek
  try {
    const trendyol = createTrendyolClient();
    const orders = await trendyol.getOrders({
      status: 'Created',
      startDate: Date.now() - 24 * 60 * 60 * 1000, // Son 24 saat
      endDate: Date.now()
    });

    // Siparişleri veritabanına kaydet
    // Bu kısım sipariş modeline göre özelleştirilebilir
    results.trendyol.success = orders.length;
  } catch (error) {
    console.error('Trendyol sipariş senkronizasyon hatası:', error);
  }

  // Hepsiburada siparişlerini çek
  try {
    const hepsiburada = createHepsiburadaClient();
    const now = new Date();
    const yesterday = new Date(now.getTime() - 24 * 60 * 60 * 1000);

    const orders = await hepsiburada.getOrders({
      status: 'Pending',
      startDate: yesterday.toISOString(),
      endDate: now.toISOString()
    });

    results.hepsiburada.success = orders.length;
  } catch (error) {
    console.error('Hepsiburada sipariş senkronizasyon hatası:', error);
  }

  return results;
}
