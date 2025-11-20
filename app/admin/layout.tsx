import Link from "next/link";
import { FiHome, FiPackage, FiShoppingCart, FiTrendingUp, FiSettings } from "react-icons/fi";

export default function AdminLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-gray-100">
      <div className="flex">
        {/* Sidebar */}
        <aside className="w-64 bg-gray-900 text-white min-h-screen">
          <div className="p-6">
            <div className="flex items-center space-x-2 mb-8">
              <div className="w-10 h-10 bg-gradient-to-r from-primary-500 to-primary-700 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-xl">A</span>
              </div>
              <div>
                <h1 className="text-xl font-bold">Admin Panel</h1>
                <p className="text-xs text-gray-400">Yönetim Paneli</p>
              </div>
            </div>

            <nav className="space-y-2">
              <Link
                href="/admin"
                className="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-gray-800 transition"
              >
                <FiHome className="w-5 h-5" />
                <span>Dashboard</span>
              </Link>
              <Link
                href="/admin/products"
                className="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-gray-800 transition"
              >
                <FiPackage className="w-5 h-5" />
                <span>Ürünler</span>
              </Link>
              <Link
                href="/admin/orders"
                className="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-gray-800 transition"
              >
                <FiShoppingCart className="w-5 h-5" />
                <span>Siparişler</span>
              </Link>
              <Link
                href="/admin/marketplace"
                className="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-gray-800 transition"
              >
                <FiTrendingUp className="w-5 h-5" />
                <span>Pazaryerleri</span>
              </Link>
              <Link
                href="/admin/settings"
                className="flex items-center space-x-3 px-4 py-3 rounded-lg hover:bg-gray-800 transition"
              >
                <FiSettings className="w-5 h-5" />
                <span>Ayarlar</span>
              </Link>
            </nav>
          </div>
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-8">
          {children}
        </main>
      </div>
    </div>
  );
}
