import mongoose, { Schema, model, models } from 'mongoose';

const CartItemSchema = new Schema({
  product: { type: Schema.Types.ObjectId, ref: 'Product', required: true },
  quantity: { type: Number, required: true, min: 1 },
  price: { type: Number, required: true }
});

const AddressSchema = new Schema({
  fullName: { type: String, required: true },
  phone: { type: String, required: true },
  address: { type: String, required: true },
  city: { type: String, required: true },
  district: { type: String, required: true },
  zipCode: String
});

const OrderSchema = new Schema({
  userId: { type: Schema.Types.ObjectId, ref: 'User', required: true },
  items: [CartItemSchema],
  total: { type: Number, required: true },
  status: {
    type: String,
    enum: ['pending', 'processing', 'shipped', 'delivered', 'cancelled'],
    default: 'pending'
  },
  shippingAddress: { type: AddressSchema, required: true },
  paymentMethod: String,
  marketplace: {
    type: String,
    enum: ['trendyol', 'hepsiburada', 'own']
  },
  marketplaceOrderId: String,
  trackingNumber: String,
  notes: String
}, {
  timestamps: true
});

const Order = models.Order || model('Order', OrderSchema);

export default Order;
