/**
 * Veritabanını örnek verilerle doldurma scripti
 * Kullanım: npx tsx scripts/seed.ts
 */

import dbConnect from '../lib/mongodb';
import Product from '../models/Product';

const sampleProducts = [
  {
    name: 'Kablosuz Kulaklık Pro',
    description: 'Yüksek kaliteli ses deneyimi sunan kablosuz kulaklık. Aktif gürültü engelleme özelliği ile kesintisiz müzik keyfi.',
    price: 1299,
    discountPrice: 999,
    images: ['https://via.placeholder.com/600x600?text=Kulaklik'],
    category: 'Elektronik',
    stock: 50,
    sku: 'WHLSS-PRO-001',
    brand: 'TechPro',
    rating: 4.5,
    reviews: 128,
    isActive: true
  },
  {
    name: 'Akıllı Saat X5',
    description: 'Sağlık takibi, bildirimler ve 5 gün pil ömrü ile akıllı yaşam deneyimi.',
    price: 2499,
    discountPrice: 1899,
    images: ['https://via.placeholder.com/600x600?text=Akilli+Saat'],
    category: 'Elektronik',
    stock: 30,
    sku: 'SMTWTCH-X5-002',
    brand: 'SmartLife',
    rating: 4.8,
    reviews: 256,
    isActive: true
  },
  {
    name: 'Spor Ayakkabı Premium',
    description: 'Hafif ve nefes alan yapısı ile koşu ve spor aktiviteleri için ideal.',
    price: 899,
    images: ['https://via.placeholder.com/600x600?text=Ayakkabi'],
    category: 'Spor',
    stock: 75,
    sku: 'SHOE-SPORT-003',
    brand: 'RunFast',
    rating: 4.3,
    reviews: 89,
    isActive: true
  },
  {
    name: 'Laptop Çantası Deri',
    description: 'Gerçek deri, 15.6" laptop uyumlu, çok bölmeli profesyonel çanta.',
    price: 599,
    discountPrice: 449,
    images: ['https://via.placeholder.com/600x600?text=Canta'],
    category: 'Moda',
    stock: 40,
    sku: 'BAG-LTHR-004',
    brand: 'LeatherCraft',
    rating: 4.6,
    reviews: 145,
    isActive: true
  },
  {
    name: 'Bluetooth Hoparlör',
    description: '360 derece ses deneyimi, su geçirmez tasarım, 12 saat pil ömrü.',
    price: 799,
    discountPrice: 599,
    images: ['https://via.placeholder.com/600x600?text=Hoparlor'],
    category: 'Elektronik',
    stock: 60,
    sku: 'SPK-BT-005',
    brand: 'SoundMax',
    rating: 4.4,
    reviews: 203,
    isActive: true
  },
  {
    name: 'Yoga Matı Premium',
    description: 'Kaymaz yüzey, 6mm kalınlık, taşıma çantalı profesyonel yoga matı.',
    price: 299,
    discountPrice: 199,
    images: ['https://via.placeholder.com/600x600?text=Yoga+Mat'],
    category: 'Spor',
    stock: 100,
    sku: 'YGA-MAT-006',
    brand: 'FitLife',
    rating: 4.7,
    reviews: 167,
    isActive: true
  }
];

async function seed() {
  try {
    await dbConnect();
    console.log('✅ MongoDB bağlantısı başarılı');

    // Mevcut ürünleri temizle
    await Product.deleteMany({});
    console.log('🗑️  Mevcut ürünler temizlendi');

    // Yeni ürünleri ekle
    await Product.insertMany(sampleProducts);
    console.log(`✅ ${sampleProducts.length} örnek ürün eklendi`);

    console.log('\n📦 Eklenen ürünler:');
    sampleProducts.forEach((product, index) => {
      console.log(`${index + 1}. ${product.name} - ${product.sku}`);
    });

    process.exit(0);
  } catch (error) {
    console.error('❌ Hata:', error);
    process.exit(1);
  }
}

seed();
