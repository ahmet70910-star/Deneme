import { FiCheck, FiRefreshCw, FiTrendingUp, FiPackage } from "react-icons/fi";

export function MarketplaceIntegration() {
  return (
    <section className="py-16 bg-gradient-to-r from-primary-600 to-primary-800 text-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h2 className="text-3xl lg:text-4xl font-bold mb-4">
            Pazaryeri Entegrasyonu
          </h2>
          <p className="text-xl text-primary-100">
            Trendyol ve Hepsiburada ile tam entegrasyon
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
          {/* Trendyol Card */}
          <div className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 border border-white/20">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <div className="bg-orange-500 rounded-lg p-3">
                  <FiTrendingUp className="w-8 h-8 text-white" />
                </div>
                <div>
                  <h3 className="text-2xl font-bold">Trendyol</h3>
                  <span className="text-sm text-green-300">Entegre ve Aktif</span>
                </div>
              </div>
              <span className="bg-green-500 text-white px-3 py-1 rounded-full text-sm font-semibold">
                Aktif
              </span>
            </div>
            <ul className="space-y-3">
              <li className="flex items-start gap-3">
                <FiCheck className="w-5 h-5 text-green-300 flex-shrink-0 mt-1" />
                <span>Otomatik ürün senkronizasyonu</span>
              </li>
              <li className="flex items-start gap-3">
                <FiCheck className="w-5 h-5 text-green-300 flex-shrink-0 mt-1" />
                <span>Gerçek zamanlı stok takibi</span>
              </li>
              <li className="flex items-start gap-3">
                <FiCheck className="w-5 h-5 text-green-300 flex-shrink-0 mt-1" />
                <span>Sipariş yönetimi ve takibi</span>
              </li>
              <li className="flex items-start gap-3">
                <FiCheck className="w-5 h-5 text-green-300 flex-shrink-0 mt-1" />
                <span>Fiyat ve kampanya senkronizasyonu</span>
              </li>
            </ul>
            <div className="mt-6 pt-6 border-t border-white/20">
              <div className="flex items-center justify-between text-sm">
                <span>Son Senkronizasyon:</span>
                <span className="font-semibold">2 dakika önce</span>
              </div>
            </div>
          </div>

          {/* Hepsiburada Card */}
          <div className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 border border-white/20">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <div className="bg-green-500 rounded-lg p-3">
                  <FiPackage className="w-8 h-8 text-white" />
                </div>
                <div>
                  <h3 className="text-2xl font-bold">Hepsiburada</h3>
                  <span className="text-sm text-green-300">Entegre ve Aktif</span>
                </div>
              </div>
              <span className="bg-green-500 text-white px-3 py-1 rounded-full text-sm font-semibold">
                Aktif
              </span>
            </div>
            <ul className="space-y-3">
              <li className="flex items-start gap-3">
                <FiCheck className="w-5 h-5 text-green-300 flex-shrink-0 mt-1" />
                <span>Otomatik ürün senkronizasyonu</span>
              </li>
              <li className="flex items-start gap-3">
                <FiCheck className="w-5 h-5 text-green-300 flex-shrink-0 mt-1" />
                <span>Gerçek zamanlı stok takibi</span>
              </li>
              <li className="flex items-start gap-3">
                <FiCheck className="w-5 h-5 text-green-300 flex-shrink-0 mt-1" />
                <span>Sipariş yönetimi ve takibi</span>
              </li>
              <li className="flex items-start gap-3">
                <FiCheck className="w-5 h-5 text-green-300 flex-shrink-0 mt-1" />
                <span>Fiyat ve kampanya senkronizasyonu</span>
              </li>
            </ul>
            <div className="mt-6 pt-6 border-t border-white/20">
              <div className="flex items-center justify-between text-sm">
                <span>Son Senkronizasyon:</span>
                <span className="font-semibold">5 dakika önce</span>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 border border-white/20">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-center">
            <div>
              <div className="flex items-center justify-center mb-3">
                <div className="bg-primary-500 rounded-full p-4">
                  <FiRefreshCw className="w-8 h-8" />
                </div>
              </div>
              <h4 className="text-xl font-semibold mb-2">Otomatik Senkronizasyon</h4>
              <p className="text-primary-100">Her 5 dakikada bir otomatik güncelleme</p>
            </div>
            <div>
              <div className="flex items-center justify-center mb-3">
                <div className="bg-primary-500 rounded-full p-4">
                  <FiPackage className="w-8 h-8" />
                </div>
              </div>
              <h4 className="text-xl font-semibold mb-2">Merkezi Yönetim</h4>
              <p className="text-primary-100">Tüm pazaryerlerini tek yerden yönetin</p>
            </div>
            <div>
              <div className="flex items-center justify-center mb-3">
                <div className="bg-primary-500 rounded-full p-4">
                  <FiTrendingUp className="w-8 h-8" />
                </div>
              </div>
              <h4 className="text-xl font-semibold mb-2">Satış Artışı</h4>
              <p className="text-primary-100">Daha fazla müşteriye ulaşın</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
