export interface Product {
  id: string;
  name: string;
  description: string;
  price: number;
  discountPrice?: number;
  images: string[];
  category: string;
  stock: number;
  sku: string;
  brand: string;
  rating?: number;
  reviews?: number;
  marketplaces?: {
    trendyol?: MarketplaceProduct;
    hepsiburada?: MarketplaceProduct;
  };
  createdAt: Date;
  updatedAt: Date;
}

export interface MarketplaceProduct {
  id: string;
  url: string;
  price: number;
  stock: number;
  isActive: boolean;
  lastSyncedAt: Date;
}

export interface Category {
  id: string;
  name: string;
  slug: string;
  image: string;
  productCount?: number;
}

export interface CartItem {
  product: Product;
  quantity: number;
}

export interface User {
  id: string;
  email: string;
  name: string;
  role: 'admin' | 'user';
  createdAt: Date;
}

export interface Order {
  id: string;
  userId: string;
  items: CartItem[];
  total: number;
  status: 'pending' | 'processing' | 'shipped' | 'delivered' | 'cancelled';
  shippingAddress: Address;
  paymentMethod: string;
  marketplace?: 'trendyol' | 'hepsiburada' | 'own';
  marketplaceOrderId?: string;
  createdAt: Date;
  updatedAt: Date;
}

export interface Address {
  fullName: string;
  phone: string;
  address: string;
  city: string;
  district: string;
  zipCode: string;
}

export interface MarketplaceConfig {
  trendyol: {
    apiKey: string;
    apiSecret: string;
    supplierId: string;
    isActive: boolean;
  };
  hepsiburada: {
    merchantId: string;
    username: string;
    password: string;
    isActive: boolean;
  };
}
