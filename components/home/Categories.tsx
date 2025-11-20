import Link from "next/link";
import { FiMonitor, FiShoppingBag, FiHome, FiActivity } from "react-icons/fi";

const categories = [
  {
    name: "Elektronik",
    slug: "elektronik",
    icon: FiMonitor,
    color: "from-blue-500 to-blue-600",
    count: 150
  },
  {
    name: "Moda",
    slug: "moda",
    icon: FiShoppingBag,
    color: "from-pink-500 to-pink-600",
    count: 200
  },
  {
    name: "Ev & Yaşam",
    slug: "ev-yasam",
    icon: FiHome,
    color: "from-green-500 to-green-600",
    count: 120
  },
  {
    name: "Spor & Outdoor",
    slug: "spor",
    icon: FiActivity,
    color: "from-orange-500 to-orange-600",
    count: 80
  }
];

export function Categories() {
  return (
    <section className="py-16 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-12">
          <h2 className="text-3xl lg:text-4xl font-bold text-gray-900 mb-4">
            Popüler Kategoriler
          </h2>
          <p className="text-lg text-gray-600">
            En çok tercih edilen kategorilerde binlerce ürün
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {categories.map((category) => {
            const Icon = category.icon;
            return (
              <Link
                key={category.slug}
                href={`/category/${category.slug}`}
                className="group"
              >
                <div className="bg-white rounded-xl shadow-md hover:shadow-xl transition-all duration-300 overflow-hidden">
                  <div className={`bg-gradient-to-r ${category.color} p-8 flex items-center justify-center group-hover:scale-105 transition-transform`}>
                    <Icon className="w-16 h-16 text-white" />
                  </div>
                  <div className="p-6 text-center">
                    <h3 className="text-xl font-semibold text-gray-900 mb-2">
                      {category.name}
                    </h3>
                    <p className="text-gray-600">{category.count} Ürün</p>
                  </div>
                </div>
              </Link>
            );
          })}
        </div>
      </div>
    </section>
  );
}
