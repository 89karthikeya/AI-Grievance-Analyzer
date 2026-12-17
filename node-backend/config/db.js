const mongoose = require('mongoose');

let isConnected = false;

const connectDB = async () => {
  try {
    await mongoose.connect(process.env.MONGO_URI, { serverSelectionTimeoutMS: 2500 });
    isConnected = true;
    console.log('✅ MongoDB Connected');
  } catch (err) {
    isConnected = false;
    console.warn('⚠️ MongoDB unavailable, using local JSON fallback:', err.message);
  }
};

connectDB.isDbConnected = () => isConnected && mongoose.connection.readyState === 1;

module.exports = connectDB;
