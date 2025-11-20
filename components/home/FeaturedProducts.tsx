'use client';

import { useState } from "react";
import Image from "next/image";
import Link from "next/link";
import { FiShoppingCart, FiHeart, FiStar } from "react-icons/fi";

// Mock data - gerçek uygulamada API'den gelecek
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
  }
];

export function FeaturedProducts() {
  const [favorites, setFavorites] = useState<string[]>([]);

  const toggleFavorite = (id: string) => {
    setFavorites(prev =>
      prev.includes(id) ? prev.filter(f => f !== id) : [...prev, id]
    );
  };

  return (
    <section className="py-16 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h2 className="text-3xl lg:text-4xl font-bold text-gray-900 mb-4">
            Öne Çıkan Ürünler
          </h2>
          <p className="text-lg text-gray-600">
            En çok satan ürünlerimizi keşfedin
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {products.map((product) => (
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

        <div className="text-center mt-12">
          <Link
            href="/products"
            className="inline-block px-8 py-3 bg-primary-600 text-white rounded-lg font-semibold hover:bg-primary-700 transition"
          >
            Tüm Ürünleri Gör
          </Link>
        </div>
      </div>
    </section>
  );
}
