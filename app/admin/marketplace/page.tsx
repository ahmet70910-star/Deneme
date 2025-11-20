'use client';

import { useState } from "react";
import { FiRefreshCw, FiCheck, FiX } from "react-icons/fi";
import toast from "react-hot-toast";

export default function MarketplacePage() {
  const [syncing, setSyncing] = useState(false);

  const handleSync = async (marketplace: string, action: string) => {
    setSyncing(true);
    try {
      const response = await fetch('/api/marketplace/sync', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ marketplace, action })
      });

      if (response.ok) {
        const data = await response.json();
        toast.success(`${marketplace} senkronizasyonu başarılı!`);
      } else {
        toast.error('Senkronizasyon hatası!');
      }
    } catch (error) {
      toast.error('Bir hata oluştu!');
    } finally {
      setSyncing(false);
    }
  };

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Pazaryeri Yönetimi</h1>
        <p className="text-gray-600 mt-2">Trendyol ve Hepsiburada entegrasyonlarını yönetin</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Trendyol Card */}
        <div className="bg-white rounded-lg shadow-md overflow-hidden">
          <div className="bg-gradient-to-r from-orange-500 to-orange-600 p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-2xl font-bold">Trendyol</h2>
                <p className="text-orange-100">Türkiye'nin E-Ticaret Platformu</p>
              </div>
              <div className="bg-green-500 px-3 py-1 rounded-full text-sm font-semibold flex items-center gap-2">
                <FiCheck className="w-4 h-4" />
                Aktif
              </div>
            </div>
          </div>

          <div className="p-6 space-y-4">
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-gray-600">Aktif Ürün</span>
              <span className="font-semibold text-gray-900">320</span>
            </div>
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-gray-600">Bekleyen Sipariş</span>
              <span className="font-semibold text-gray-900">12</span>
            </div>
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-gray-600">Son Senkronizasyon</span>
              <span className="text-sm text-gray-600">5 dakika önce</span>
            </div>
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-gray-600">Bu Ay Satış</span>
              <span className="font-semibold text-green-600">₺45,230</span>
            </div>

            <div className="pt-4 space-y-3">
              <button
                onClick={() => handleSync('trendyol', 'sync_products')}
                disabled={syncing}
                className="w-full bg-orange-500 text-white py-3 rounded-lg hover:bg-orange-600 transition flex items-center justify-center gap-2 font-semibold disabled:opacity-50"
              >
                <FiRefreshCw className={`w-5 h-5 ${syncing ? 'animate-spin' : ''}`} />
                Ürünleri Senkronize Et
              </button>
              <button
                onClick={() => handleSync('trendyol', 'sync_orders')}
                disabled={syncing}
                className="w-full bg-gray-200 text-gray-900 py-3 rounded-lg hover:bg-gray-300 transition flex items-center justify-center gap-2 font-semibold disabled:opacity-50"
              >
                <FiRefreshCw className={`w-5 h-5 ${syncing ? 'animate-spin' : ''}`} />
                Siparişleri Senkronize Et
              </button>
            </div>
          </div>
        </div>

        {/* Hepsiburada Card */}
        <div className="bg-white rounded-lg shadow-md overflow-hidden">
          <div className="bg-gradient-to-r from-green-500 to-green-600 p-6 text-white">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-2xl font-bold">Hepsiburada</h2>
                <p className="text-green-100">Teknoloji ve Daha Fazlası</p>
              </div>
              <div className="bg-green-500 px-3 py-1 rounded-full text-sm font-semibold flex items-center gap-2">
                <FiCheck className="w-4 h-4" />
                Aktif
              </div>
            </div>
          </div>

          <div className="p-6 space-y-4">
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-gray-600">Aktif Ürün</span>
              <span className="font-semibold text-gray-900">180</span>
            </div>
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-gray-600">Bekleyen Sipariş</span>
              <span className="font-semibold text-gray-900">8</span>
            </div>
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-gray-600">Son Senkronizasyon</span>
              <span className="text-sm text-gray-600">3 dakika önce</span>
            </div>
            <div className="flex items-center justify-between py-3 border-b">
              <span className="text-gray-600">Bu Ay Satış</span>
              <span className="font-semibold text-green-600">₺32,100</span>
            </div>

            <div className="pt-4 space-y-3">
              <button
                onClick={() => handleSync('hepsiburada', 'sync_products')}
                disabled={syncing}
                className="w-full bg-green-500 text-white py-3 rounded-lg hover:bg-green-600 transition flex items-center justify-center gap-2 font-semibold disabled:opacity-50"
              >
                <FiRefreshCw className={`w-5 h-5 ${syncing ? 'animate-spin' : ''}`} />
                Ürünleri Senkronize Et
              </button>
              <button
                onClick={() => handleSync('hepsiburada', 'sync_orders')}
                disabled={syncing}
                className="w-full bg-gray-200 text-gray-900 py-3 rounded-lg hover:bg-gray-300 transition flex items-center justify-center gap-2 font-semibold disabled:opacity-50"
              >
                <FiRefreshCw className={`w-5 h-5 ${syncing ? 'animate-spin' : ''}`} />
                Siparişleri Senkronize Et
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Sync Settings */}
      <div className="mt-6 bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Otomatik Senkronizasyon Ayarları</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <label className="flex items-center space-x-3">
              <input type="checkbox" defaultChecked className="w-5 h-5 text-primary-600" />
              <span className="text-gray-700">Otomatik ürün senkronizasyonu</span>
            </label>
            <p className="text-sm text-gray-500 ml-8 mt-1">Her 5 dakikada bir stok ve fiyat güncellenir</p>
          </div>
          <div>
            <label className="flex items-center space-x-3">
              <input type="checkbox" defaultChecked className="w-5 h-5 text-primary-600" />
              <span className="text-gray-700">Otomatik sipariş senkronizasyonu</span>
            </label>
            <p className="text-sm text-gray-500 ml-8 mt-1">Her 10 dakikada bir yeni siparişler kontrol edilir</p>
          </div>
        </div>
      </div>
    </div>
  );
}
