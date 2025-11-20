'use client';

import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { FiShoppingCart, FiHeart, FiStar, FiFilter } from "react-icons/fi";

// Mock data
const categories = ["Tümü", "Elektronik", "Moda", "Ev & Yaşam", "Spor"];

const products = [
  {
    id: "1",
    name: "Kablosuz Kulaklık Pro",
    price: 1299,
    discountPrice: 999,
    image: "https://via.placeholder.com/300x300?text=Kulaklik",
    rating: 4.5,
    reviews: 128,
    category: "Elektronik",
    marketplaces: ["trendyol", "hepsiburada"]
  },
  {
    id: "2",
    name: "Akıllı Saat X5",
    price: 2499,
    discountPrice: 1899,
    image: "https://via.placeholder.com/300x300?text=Akilli+Saat",
    rating: 4.8,
    reviews: 256,
    category: "Elektronik",
    marketplaces: ["trendyol"]
  },
  {
    id: "3",
    name: "Spor Ayakkabı Premium",
    price: 899,
    image: "https://via.placeholder.com/300x300?text=Ayakkabi",
    rating: 4.3,
    reviews: 89,
    category: "Spor",
    marketplaces: ["hepsiburada"]
  },
  {
    id: "4",
    name: "Laptop Çantası Deri",
    price: 599,
    discountPrice: 449,
    image: "https://via.placeholder.com/300x300?text=Canta",
    rating: 4.6,
    reviews: 145,
    category: "Moda",
    marketplaces: ["trendyol", "hepsiburada"]
  },
  {
    id: "5",
    name: "Bluetooth Hoparlör",
    price: 799,
    discountPrice: 599,
    image: "https://via.placeholder.com/300x300?text=Hoparlor",
    rating: 4.4,
    reviews: 203,
    category: "Elektronik",
    marketplaces: ["trendyol"]
  },
  {
    id: "6",
    name: "Yoga Matı Premium",
    price: 299,
    discountPrice: 199,
    image: "https://via.placeholder.com/300x300?text=Yoga+Mat",
    rating: 4.7,
    reviews: 167,
    category: "Spor",
    marketplaces: ["hepsiburada"]
  }
];

export default function ProductsPage() {
  const [selectedCategory, setSelectedCategory] = useState("Tümü");
  const [favorites, setFavorites] = useState<string[]>([]);
  const [priceRange, setPriceRange] = useState<[number, number]>([0, 5000]);

  const toggleFavorite = (id: string) => {
    setFavorites(prev =>
      prev.includes(id) ? prev.filter(f => f !== id) : [...prev, id]
    );
  };

  const filteredProducts = products.filter(p =>
    selectedCategory === "Tümü" || p.category === selectedCategory
  );

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Tüm Ürünler</h1>
          <p className="text-gray-600">{filteredProducts.length} ürün bulundu</p>
        </div>

        <div className="flex flex-col lg:flex-row gap-8">
          {/* Filters Sidebar */}
          <aside className="lg:w-64 flex-shrink-0">
            <div className="bg-white rounded-lg shadow-md p-6 sticky top-20">
              <div className="flex items-center gap-2 mb-4">
                <FiFilter className="w-5 h-5 text-gray-600" />
                <h2 className="text-lg font-semibold text-gray-900">Filtrele</h2>
              </div>

              {/* Categories */}
              <div className="mb-6">
                <h3 className="font-semibold text-gray-900 mb-3">Kategoriler</h3>
                <div className="space-y-2">
                  {categories.map((category) => (
                    <button
                      key={category}
                      onClick={() => setSelectedCategory(category)}
                      className={`w-full text-left px-3 py-2 rounded-lg transition ${
                        selectedCategory === category
                          ? 'bg-primary-500 text-white'
                          : 'hover:bg-gray-100 text-gray-700'
                      }`}
                    >
                      {category}
                    </button>
                  ))}
                </div>
              </div>

              {/* Price Range */}
              <div className="mb-6">
                <h3 className="font-semibold text-gray-900 mb-3">Fiyat Aralığı</h3>
                <div className="space-y-2">
                  <input
                    type="range"
                    min="0"
                    max="5000"
                    step="100"
                    value={priceRange[1]}
                    onChange={(e) => setPriceRange([0, parseInt(e.target.value)])}
                    className="w-full"
                  />
                  <div className="flex justify-between text-sm text-gray-600">
                    <span>₺0</span>
                    <span>₺{priceRange[1]}</span>
                  </div>
                </div>
              </div>

              {/* Marketplace Filter */}
              <div>
                <h3 className="font-semibold text-gray-900 mb-3">Pazaryeri</h3>
                <div className="space-y-2">
                  <label className="flex items-center space-x-2">
                    <input type="checkbox" className="rounded text-primary-600" defaultChecked />
                    <span className="text-sm text-gray-700">Trendyol</span>
                  </label>
                  <label className="flex items-center space-x-2">
                    <input type="checkbox" className="rounded text-primary-600" defaultChecked />
                    <span className="text-sm text-gray-700">Hepsiburada</span>
                  </label>
                </div>
              </div>
            </div>
          </aside>

          {/* Products Grid */}
          <div className="flex-1">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {filteredProducts.map((product) => (
                <div
                  key={product.id}
                  className="bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden group"
                >
                  <div className="relative aspect-square overflow-hidden bg-gray-100">
                    <Image
                      src={product.image}
                      alt={product.name}
                      fill
                      className="object-cover group-hover:scale-110 transition-transform duration-300"
                    />
                    <button
                      onClick={() => toggleFavorite(product.id)}
                      className="absolute top-3 right-3 bg-white rounded-full p-2 shadow-md hover:bg-red-50 transition"
                    >
                      <FiHeart
                        className={`w-5 h-5 ${
                          favorites.includes(product.id)
                            ? "fill-red-500 text-red-500"
                            : "text-gray-600"
                        }`}
                      />
                    </button>
                    {product.discountPrice && (
                      <div className="absolute top-3 left-3 bg-red-500 text-white px-2 py-1 rounded-lg text-sm font-semibold">
                        {Math.round(((product.price - product.discountPrice) / product.price) * 100)}% İndirim
                      </div>
                    )}
                    <div className="absolute bottom-3 left-3 right-3 flex gap-2">
                      {product.marketplaces.includes("trendyol") && (
                        <span className="bg-orange-500 text-white px-2 py-1 rounded text-xs font-semibold">
                          Trendyol
                        </span>
                      )}
                      {product.marketplaces.includes("hepsiburada") && (
                        <span className="bg-green-500 text-white px-2 py-1 rounded text-xs font-semibold">
                          HB
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="p-4">
                    <div className="text-sm text-gray-500 mb-1">{product.category}</div>
                    <Link href={`/product/${product.id}`}>
                      <h3 className="text-lg font-semibold text-gray-900 mb-2 hover:text-primary-600 transition line-clamp-2">
                        {product.name}
                      </h3>
                    </Link>
                    <div className="flex items-center gap-1 mb-3">
                      <FiStar className="w-4 h-4 text-yellow-400 fill-yellow-400" />
                      <span className="text-sm font-medium">{product.rating}</span>
                      <span className="text-sm text-gray-500">({product.reviews})</span>
                    </div>
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        {product.discountPrice ? (
                          <>
                            <div className="text-xl font-bold text-gray-900">
                              {product.discountPrice} ₺
                            </div>
                            <div className="text-sm text-gray-500 line-through">
                              {product.price} ₺
                            </div>
                          </>
                        ) : (
                          <div className="text-xl font-bold text-gray-900">
                            {product.price} ₺
                          </div>
                        )}
                      </div>
                    </div>
                    <button className="w-full bg-primary-600 text-white py-2 rounded-lg hover:bg-primary-700 transition flex items-center justify-center gap-2 font-semibold">
                      <FiShoppingCart className="w-5 h-5" />
                      Sepete Ekle
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
