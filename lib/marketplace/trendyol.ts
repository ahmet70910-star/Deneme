import axios, { AxiosInstance } from 'axios';

interface TrendyolConfig {
  apiKey: string;
  apiSecret: string;
  supplierId: string;
}

interface TrendyolProduct {
  barcode: string;
  title: string;
  productMainId: string;
  brandId: number;
  categoryId: number;
  quantity: number;
  stockCode: string;
  dimensionalWeight: number;
  description: string;
  currencyType: string;
  listPrice: number;
  salePrice: number;
  vatRate: number;
  cargoCompanyId: number;
  images: Array<{ url: string }>;
  attributes: Array<{ attributeId: number; attributeValueId: number }>;
}

interface TrendyolOrder {
  orderNumber: string;
  orderDate: number;
  status: string;
  totalPrice: number;
  customerFirstName: string;
  customerLastName: string;
  lines: Array<{
    barcode: string;
    quantity: number;
    price: number;
    productName: string;
  }>;
  shipmentAddress: {
    firstName: string;
    lastName: string;
    address1: string;
    city: string;
    district: string;
  };
}

export class TrendyolAPI {
  private client: AxiosInstance;
  private config: TrendyolConfig;

  constructor(config: TrendyolConfig) {
    this.config = config;
    this.client = axios.create({
      baseURL: 'https://api.trendyol.com/sapigw/suppliers',
      headers: {
        'User-Agent': config.supplierId,
        'Authorization': `Basic ${Buffer.from(`${config.apiKey}:${config.apiSecret}`).toString('base64')}`,
        'Content-Type': 'application/json'
      }
    });
  }

  /**
   * Ürün oluştur veya güncelle
   */
  async createOrUpdateProduct(product: Partial<TrendyolProduct>) {
    try {
      const response = await this.client.post(
        `/${this.config.supplierId}/v2/products`,
        { items: [product] }
      );
      return response.data;
    } catch (error: any) {
      console.error('Trendyol ürün oluşturma hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Stok güncelle
   */
  async updateStock(barcode: string, quantity: number) {
    try {
      const response = await this.client.post(
        `/${this.config.supplierId}/v2/products/price-and-inventory`,
        {
          items: [{ barcode, quantity }]
        }
      );
      return response.data;
    } catch (error: any) {
      console.error('Trendyol stok güncelleme hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Fiyat güncelle
   */
  async updatePrice(barcode: string, listPrice: number, salePrice: number) {
    try {
      const response = await this.client.post(
        `/${this.config.supplierId}/v2/products/price-and-inventory`,
        {
          items: [{ barcode, listPrice, salePrice }]
        }
      );
      return response.data;
    } catch (error: any) {
      console.error('Trendyol fiyat güncelleme hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Siparişleri getir
   */
  async getOrders(params?: {
    status?: string;
    startDate?: number;
    endDate?: number;
    page?: number;
    size?: number;
  }) {
    try {
      const response = await this.client.get<{ content: TrendyolOrder[] }>(
        `/${this.config.supplierId}/orders`,
        { params }
      );
      return response.data.content;
    } catch (error: any) {
      console.error('Trendyol sipariş getirme hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Sipariş detayı getir
   */
  async getOrderDetail(orderNumber: string) {
    try {
      const response = await this.client.get<TrendyolOrder>(
        `/${this.config.supplierId}/orders/${orderNumber}`
      );
      return response.data;
    } catch (error: any) {
      console.error('Trendyol sipariş detayı hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Sipariş durumu güncelle (kargo bilgisi ekle)
   */
  async updateOrderStatus(orderNumber: string, trackingNumber: string, cargoCompanyId: number) {
    try {
      const response = await this.client.post(
        `/${this.config.supplierId}/orders/${orderNumber}/shipment`,
        {
          trackingNumber,
          cargoCompanyId
        }
      );
      return response.data;
    } catch (error: any) {
      console.error('Trendyol sipariş güncelleme hatası:', error.response?.data || error.message);
      throw error;
    }
  }

  /**
   * Ürünleri getir
   */
  async getProducts(params?: {
    approved?: boolean;
    page?: number;
    size?: number;
  }) {
    try {
      const response = await this.client.get(
        `/${this.config.supplierId}/products`,
        { params }
      );
      return response.data;
    } catch (error: any) {
      console.error('Trendyol ürün listesi hatası:', error.response?.data || error.message);
      throw error;
    }
  }
}

// Export factory function
export function createTrendyolClient(config?: TrendyolConfig) {
  const defaultConfig: TrendyolConfig = {
    apiKey: process.env.TRENDYOL_API_KEY || '',
    apiSecret: process.env.TRENDYOL_API_SECRET || '',
    supplierId: process.env.TRENDYOL_SUPPLIER_ID || ''
  };

  return new TrendyolAPI(config || defaultConfig);
}
