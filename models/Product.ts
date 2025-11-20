import mongoose, { Schema, model, models } from 'mongoose';

const MarketplaceProductSchema = new Schema({
  id: { type: String, required: true },
  url: String,
  price: Number,
  stock: Number,
  isActive: { type: Boolean, default: true },
  lastSyncedAt: { type: Date, default: Date.now }
});

const ProductSchema = new Schema({
  name: { type: String, required: true },
  description: { type: String, required: true },
  price: { type: Number, required: true },
  discountPrice: Number,
  images: [String],
  category: { type: String, required: true },
  stock: { type: Number, required: true, default: 0 },
  sku: { type: String, required: true, unique: true },
  brand: String,
  rating: { type: Number, default: 0 },
  reviews: { type: Number, default: 0 },
  marketplaces: {
    trendyol: MarketplaceProductSchema,
    hepsiburada: MarketplaceProductSchema
  },
  isActive: { type: Boolean, default: true }
}, {
  timestamps: true
});

const Product = models.Product || model('Product', ProductSchema);

export default Product;
