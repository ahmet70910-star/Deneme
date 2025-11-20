import mongoose, { Schema, model, models } from 'mongoose';

const UserSchema = new Schema({
  email: { type: String, required: true, unique: true },
  password: { type: String, required: true },
  name: { type: String, required: true },
  role: { type: String, enum: ['admin', 'user'], default: 'user' },
  phone: String,
  address: {
    fullName: String,
    phone: String,
    address: String,
    city: String,
    district: String,
    zipCode: String
  }
}, {
  timestamps: true
});

const User = models.User || model('User', UserSchema);

export default User;
