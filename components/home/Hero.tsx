import Link from "next/link";
import { FiShoppingBag, FiTrendingUp } from "react-icons/fi";

export function Hero() {
  return (
    <section className="relative bg-gradient-to-r from-primary-600 to-primary-800 text-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 lg:py-28">
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
          <div className="space-y-6">
            <h1 className="text-4xl lg:text-6xl font-bold leading-tight">
              Modern E-Ticaret Platformu
            </h1>
            <p className="text-xl lg:text-2xl text-primary-100">
              Trendyol ve Hepsiburada entegrasyonu ile işinizi büyütün
            </p>
            <p className="text-lg text-primary-50">
              Pazaryerlerinde kolayca satış yapın, stoklarınızı tek yerden yönetin, siparişlerinizi otomatik senkronize edin.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 pt-4">
              <Link
                href="/products"
                className="inline-flex items-center justify-center px-8 py-4 bg-white text-primary-700 rounded-lg font-semibold hover:bg-primary-50 transition shadow-lg"
              >
                <FiShoppingBag className="mr-2" />
                Ürünleri İncele
              </Link>
              <Link
                href="/marketplace"
                className="inline-flex items-center justify-center px-8 py-4 bg-primary-700 text-white rounded-lg font-semibold hover:bg-primary-800 transition border-2 border-white"
              >
                <FiTrendingUp className="mr-2" />
                Pazaryerleri
              </Link>
            </div>
            <div className="flex items-center gap-8 pt-6">
              <div className="text-center">
                <div className="text-3xl font-bold">500+</div>
                <div className="text-primary-100 text-sm">Aktif Ürün</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold">1000+</div>
                <div className="text-primary-100 text-sm">Mutlu Müşteri</div>
              </div>
              <div className="text-center">
                <div className="text-3xl font-bold">2</div>
                <div className="text-primary-100 text-sm">Pazaryeri</div>
              </div>
            </div>
          </div>
          <div className="hidden lg:block">
            <div className="relative">
              <div className="absolute -inset-4 bg-white/10 rounded-3xl blur-2xl"></div>
              <div className="relative bg-white/10 backdrop-blur-sm rounded-2xl p-8 border border-white/20">
                <div className="space-y-4">
                  <div className="flex items-center justify-between bg-white/20 rounded-lg p-4">
                    <span className="font-semibold">Trendyol Entegrasyonu</span>
                    <span className="bg-green-500 text-white px-3 py-1 rounded-full text-sm font-semibold">Aktif</span>
                  </div>
                  <div className="flex items-center justify-between bg-white/20 rounded-lg p-4">
                    <span className="font-semibold">Hepsiburada Entegrasyonu</span>
                    <span className="bg-green-500 text-white px-3 py-1 rounded-full text-sm font-semibold">Aktif</span>
                  </div>
                  <div className="bg-white/20 rounded-lg p-4">
                    <div className="text-sm text-primary-100 mb-2">Günlük Sipariş Senkronizasyonu</div>
                    <div className="flex items-center gap-2">
                      <div className="flex-1 bg-white/30 rounded-full h-2">
                        <div className="bg-green-400 h-2 rounded-full w-4/5"></div>
                      </div>
                      <span className="text-sm font-semibold">80%</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div className="absolute bottom-0 left-0 right-0">
        <svg viewBox="0 0 1440 120" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M0 120L60 110C120 100 240 80 360 70C480 60 600 60 720 65C840 70 960 80 1080 85C1200 90 1320 90 1380 90L1440 90V120H1380C1320 120 1200 120 1080 120C960 120 840 120 720 120C600 120 480 120 360 120C240 120 120 120 60 120H0Z" fill="white"/>
        </svg>
      </div>
    </section>
  );
}
