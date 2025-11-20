# Modern E-Ticaret Platformu

Trendyol ve Hepsiburada pazaryerleri ile entegre modern e-ticaret platformu. Next.js 14, TypeScript, ve Tailwind CSS ile geliştirilmiştir.

## 🚀 Özellikler

### 🏪 Temel E-Ticaret Özellikleri
- Modern ve responsive tasarım
- Ürün listeleme ve detay sayfaları
- Kategori bazlı filtreleme
- Alışveriş sepeti yönetimi
- Ürün arama ve filtreleme
- Favorilere ekleme

### 🔗 Pazaryeri Entegrasyonları
- **Trendyol API Entegrasyonu**
  - Otomatik ürün senkronizasyonu
  - Stok ve fiyat güncelleme
  - Sipariş yönetimi
  - Kargo takibi

- **Hepsiburada API Entegrasyonu**
  - Otomatik ürün senkronizasyonu
  - Stok ve fiyat güncelleme
  - Sipariş yönetimi
  - Kargo takibi

### 📊 Admin Paneli
- Dashboard ve istatistikler
- Ürün yönetimi
- Sipariş takibi
- Pazaryeri senkronizasyon yönetimi
- Otomatik senkronizasyon ayarları

## 🛠️ Teknolojiler

- **Frontend:** Next.js 14 (App Router), React 18, TypeScript
- **Styling:** Tailwind CSS
- **Veritabanı:** MongoDB (Mongoose)
- **State Management:** Zustand
- **API Integration:** Axios
- **Icons:** React Icons
- **Notifications:** React Hot Toast

## 📦 Kurulum

### Gereksinimler
- Node.js 18+
- npm veya yarn
- MongoDB

### Adımlar

1. **Bağımlılıkları yükleyin:**
```bash
npm install
```

2. **Ortam değişkenlerini ayarlayın:**

`.env.local` dosyasını düzenleyin ve kendi API anahtarlarınızı ekleyin:

```env
# MongoDB
MONGODB_URI=mongodb://localhost:27017/ecommerce

# NextAuth
NEXTAUTH_SECRET=your-secret-key-here
NEXTAUTH_URL=http://localhost:3000

# Trendyol API
TRENDYOL_API_KEY=your-trendyol-api-key
TRENDYOL_API_SECRET=your-trendyol-api-secret
TRENDYOL_SUPPLIER_ID=your-supplier-id

# Hepsiburada API
HEPSIBURADA_MERCHANT_ID=your-merchant-id
HEPSIBURADA_USERNAME=your-username
HEPSIBURADA_PASSWORD=your-password
```

3. **Geliştirme sunucusunu başlatın:**
```bash
npm run dev
```

4. Tarayıcınızda [http://localhost:3000](http://localhost:3000) adresini açın.

## 📁 Proje Yapısı

```
├── app/
│   ├── admin/              # Admin paneli sayfaları
│   │   ├── marketplace/    # Pazaryeri yönetimi
│   │   └── page.tsx        # Admin dashboard
│   ├── api/                # API route'ları
│   │   ├── products/       # Ürün API'leri
│   │   └── marketplace/    # Pazaryeri API'leri
│   ├── cart/               # Alışveriş sepeti
│   ├── products/           # Ürün listeleme
│   └── page.tsx            # Ana sayfa
├── components/
│   ├── home/               # Ana sayfa bileşenleri
│   └── layout/             # Layout bileşenleri (Navbar, Footer)
├── lib/
│   ├── marketplace/        # Pazaryeri entegrasyonları
│   │   ├── trendyol.ts     # Trendyol API client
│   │   ├── hepsiburada.ts  # Hepsiburada API client
│   │   └── sync.ts         # Senkronizasyon fonksiyonları
│   └── mongodb.ts          # MongoDB bağlantısı
├── models/                 # MongoDB modelleri
│   ├── Product.ts
│   ├── User.ts
│   └── Order.ts
└── types/                  # TypeScript type tanımlamaları
```

## 🔌 API Kullanımı

### Ürün API'leri

**Ürünleri Listele:**
```typescript
GET /api/products
Query params: ?category=elektronik&search=kulaklık&page=1&limit=12
```

**Ürün Oluştur:**
```typescript
POST /api/products
Body: {
  name: "Ürün Adı",
  price: 999,
  description: "Açıklama",
  ...
}
```

### Pazaryeri Senkronizasyonu

**Ürünleri Senkronize Et:**
```typescript
POST /api/marketplace/sync
Body: {
  action: "sync_products",
  marketplace: "trendyol" // veya "hepsiburada" veya boş (her ikisi)
}
```

**Siparişleri Senkronize Et:**
```typescript
POST /api/marketplace/sync
Body: {
  action: "sync_orders"
}
```

## 🎨 Özelleştirme

### Renkler
`tailwind.config.ts` dosyasında primary renk paletini özelleştirebilirsiniz:

```typescript
colors: {
  primary: {
    50: '#f0f9ff',
    // ...
    900: '#0c4a6e',
  },
}
```

### Logo
- `components/layout/Navbar.tsx` ve `Footer.tsx` dosyalarında logo bölümünü özelleştirebilirsiniz.

## 📱 Responsive Tasarım

Platform, tüm ekran boyutları için optimize edilmiştir:
- 📱 Mobil (< 640px)
- 📱 Tablet (640px - 1024px)
- 💻 Desktop (> 1024px)

## 🔐 Güvenlik

- HTTPS zorunlu
- Ortam değişkenleri ile güvenli yapılandırma
- MongoDB connection string gizliliği
- API anahtarlarının güvenli saklanması

## 🚀 Production Build

```bash
# Build oluştur
npm run build

# Production sunucusunu başlat
npm start
```

## 📝 API Dokümantasyonu

### Trendyol API
- [Trendyol API Dokümantasyonu](https://developer.trendyol.com/)

### Hepsiburada API
- [Hepsiburada Entegrasyon Dokümantasyonu](https://hepsiburada.developer.azure-api.net/)

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing-feature`)
3. Commit yapın (`git commit -m 'feat: Add amazing feature'`)
4. Push yapın (`git push origin feature/amazing-feature`)
5. Pull Request açın

## 📄 Lisans

Bu proje MIT lisansı ile lisanslanmıştır.

## 🆘 Destek

Sorularınız için:
- Issue açın
- Email: info@modernshop.com

## 🎯 Roadmap

- [ ] Ödeme entegrasyonu (iyzico, PayTR)
- [ ] Kullanıcı kimlik doğrulama (NextAuth)
- [ ] Sipariş takip sistemi
- [ ] Email bildirimleri
- [ ] SMS entegrasyonu
- [ ] Çoklu dil desteği
- [ ] SEO optimizasyonu
- [ ] Analytics entegrasyonu
- [ ] Mobil uygulama

## 💡 Notlar

- Bu proje demo amaçlı hazırlanmıştır.
- Gerçek production ortamında ek güvenlik önlemleri alınmalıdır.
- API anahtarları asla commit edilmemelidir.
- MongoDB bağlantı stringi production'da güvenli şekilde saklanmalıdır.
