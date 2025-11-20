'use client';

import { FiPackage, FiShoppingCart, FiTrendingUp, FiDollarSign } from "react-icons/fi";

export default function AdminDashboard() {
  const stats = [
    {
      title: "Toplam Ürün",
      value: "500",
      icon: FiPackage,
      color: "bg-blue-500",
      change: "+12%"
    },
    {
      title: "Bekleyen Sipariş",
      value: "45",
      icon: FiShoppingCart,
      color: "bg-orange-500",
      change: "+5%"
    },
    {
      title: "Pazaryeri Satışı",
      value: "1,234",
      icon: FiTrendingUp,
      color: "bg-green-500",
      change: "+23%"
    },
    {
      title: "Toplam Gelir",
      value: "₺125,430",
      icon: FiDollarSign,
      color: "bg-purple-500",
      change: "+18%"
    }
  ];

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">E-ticaret platformunuzun genel görünümü</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {stats.map((stat, index) => {
          const Icon = stat.icon;
          return (
            <div key={index} className="bg-white rounded-lg shadow-md p-6">
              <div className="flex items-center justify-between mb-4">
                <div className={`${stat.color} rounded-lg p-3`}>
                  <Icon className="w-6 h-6 text-white" />
                </div>
                <span className="text-green-600 text-sm font-semibold">{stat.change}</span>
              </div>
              <h3 className="text-gray-600 text-sm">{stat.title}</h3>
              <p className="text-2xl font-bold text-gray-900 mt-1">{stat.value}</p>
            </div>
          );
        })}
      </div>

      {/* Charts & Tables Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Orders */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Son Siparişler</h2>
          <div className="space-y-3">
            {[1, 2, 3, 4].map((item) => (
              <div key={item} className="flex items-center justify-between py-3 border-b">
                <div>
                  <p className="font-semibold text-gray-900">Sipariş #{1000 + item}</p>
                  <p className="text-sm text-gray-600">2 ürün</p>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-gray-900">₺{(Math.random() * 1000).toFixed(2)}</p>
                  <span className="text-xs bg-orange-100 text-orange-800 px-2 py-1 rounded">
                    Bekliyor
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Marketplace Stats */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-bold text-gray-900 mb-4">Pazaryeri İstatistikleri</h2>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className="bg-orange-500 text-white px-3 py-1 rounded text-sm font-semibold">
                  Trendyol
                </div>
                <div>
                  <p className="text-sm text-gray-600">Aktif Ürün</p>
                  <p className="font-semibold text-gray-900">320</p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm text-gray-600">Satış</p>
                <p className="font-semibold text-gray-900">₺45,230</p>
              </div>
            </div>
            <div className="h-2 bg-gray-200 rounded-full">
              <div className="h-2 bg-orange-500 rounded-full" style={{ width: '65%' }}></div>
            </div>

            <div className="flex items-center justify-between mt-6">
              <div className="flex items-center space-x-3">
                <div className="bg-green-500 text-white px-3 py-1 rounded text-sm font-semibold">
                  Hepsiburada
                </div>
                <div>
                  <p className="text-sm text-gray-600">Aktif Ürün</p>
                  <p className="font-semibold text-gray-900">180</p>
                </div>
              </div>
              <div className="text-right">
                <p className="text-sm text-gray-600">Satış</p>
                <p className="font-semibold text-gray-900">₺32,100</p>
              </div>
            </div>
            <div className="h-2 bg-gray-200 rounded-full">
              <div className="h-2 bg-green-500 rounded-full" style={{ width: '45%' }}></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
