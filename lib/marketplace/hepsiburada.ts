import axios, { AxiosInstance } from 'axios';

interface HepsiburadaConfig {
  merchantId: string;
  username: string;
  password: string;
}

interface HepsiburadaProduct {
  merchantSku: string;
  HBSku?: string;
  ProductName: string;
  ProductDescription: string;
  CategoryId: number;
  BrandName: string;
  Price: number;
  AvailableStock: number;
  DispatchTime: number;
  CargoCompany1: string;
  Images: Array<{ Url: string }>;
  Attributes: Array<{ Name: string; Value: string }>;
}

interface HepsiburadaOrder {
  orderNumber: string;
  orderDate: string;
  status: string;
  totalAmount: number;
  customer: {
    name: string;
    email: string;
    phone: string;
  };
  items: Array<{
    merchantSku: string;
    quantity: number;
    price: number;
    productName: string;
  }>;
  shippingAddress: {
    recipientName: string;
    address: string;
    city: string;
    district: string;
    postalCode: string;
  };
}

export class HepsiburadaAPI {
  private client: AxiosInstance;
  private config: HepsiburadaConfig;
  private token: string | null = null;

  constructor(config: HepsiburadaConfig) {
    this.config = config;
    this.client = axios.create({
      baseURL: 'https://mpop.hepsiburada.com/v2',
      headers: {
        'Content-Type': 'application/json'
      }
    });
  }

  /**
   * API token'ı al
   */
  private async authenticate() {
    try {
      const response = await this.client.post('/auth/token', {
        username: this.config.username,
        password: this.config.password
      });
      this.token = response.data.access_token;
      this.client.defaults.headers.common['Authorization'] = `Bearer ${this.token}`;
    } catch (error: any) {
      console.error('Hepsiburada kimlik doğrulama hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Request öncesi token kontrolü
   */
  private async ensureAuthenticated() {
    if (!this.token) {
      await this.authenticate();
    }
  }

  /**
   * Ürün oluştur veya güncelle
   */
  async createOrUpdateProduct(product: Partial<HepsiburadaProduct>) {
    await this.ensureAuthenticated();
    try {
      const response = await this.client.post(
        `/merchants/${this.config.merchantId}/products`,
        product
      );
      return response.data;
    } catch (error: any) {
      console.error('Hepsiburada ürün oluşturma hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Stok güncelle
   */
  async updateStock(merchantSku: string, stock: number) {
    await this.ensureAuthenticated();
    try {
      const response = await this.client.put(
        `/merchants/${this.config.merchantId}/products/${merchantSku}/stock`,
        { AvailableStock: stock }
      );
      return response.data;
    } catch (error: any) {
      console.error('Hepsiburada stok güncelleme hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Fiyat güncelle
   */
  async updatePrice(merchantSku: string, price: number) {
    await this.ensureAuthenticated();
    try {
      const response = await this.client.put(
        `/merchants/${this.config.merchantId}/products/${merchantSku}/price`,
        { Price: price }
      );
      return response.data;
    } catch (error: any) {
      console.error('Hepsiburada fiyat güncelleme hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Siparişleri getir
   */
  async getOrders(params?: {
    status?: string;
    startDate?: string;
    endDate?: string;
    page?: number;
    size?: number;
  }) {
    await this.ensureAuthenticated();
    try {
      const response = await this.client.get<{ items: HepsiburadaOrder[] }>(
        `/merchants/${this.config.merchantId}/orders`,
        { params }
      );
      return response.data.items;
    } catch (error: any) {
      console.error('Hepsiburada sipariş getirme hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Sipariş detayı getir
   */
  async getOrderDetail(orderNumber: string) {
    await this.ensureAuthenticated();
    try {
      const response = await this.client.get<HepsiburadaOrder>(
        `/merchants/${this.config.merchantId}/orders/${orderNumber}`
      );
      return response.data;
    } catch (error: any) {
      console.error('Hepsiburada sipariş detayı hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Sipariş durumu güncelle (kargo bilgisi ekle)
   */
  async updateOrderStatus(orderNumber: string, trackingNumber: string, cargoCompany: string) {
    await this.ensureAuthenticated();
    try {
      const response = await this.client.post(
        `/merchants/${this.config.merchantId}/orders/${orderNumber}/shipment`,
        {
          trackingNumber,
          cargoCompany
          }
      );
      return response.data;
    } catch (error: any) {
      console.error('Hepsiburada sipariş güncelleme hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Ürünleri getir
   */
  async getProducts(params?: {
    page?: number;
    size?: number;
  }) {
    await this.ensureAuthenticated();
    try {
      const response = await this.client.get(
        `/merchants/${this.config.merchantId}/products`,
        { params }
      );
      return response.data;
    } catch (error: any) {
      console.error('Hepsiburada ürün listesi hatası:', error.response?.data || error.message);
      throw error;
    }
  }
}

// Export factory function
export function createHepsiburadaClient(config?: HepsiburadaConfig) {
  const defaultConfig: HepsiburadaConfig = {
    merchantId: process.env.HEPSIBURADA_MERCHANT_ID || '',
    username: process.env.HEPSIBURADA_USERNAME || '',
    password: process.env.HEPSIBURADA_PASSWORD || ''
  };

  return new HepsiburadaAPI(config || defaultConfig);
}
