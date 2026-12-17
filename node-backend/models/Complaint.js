const mongoose = require('mongoose');

const ComplaintSchema = new mongoose.Schema({
  complaintText: { type: String, required: true },
  predictedCategory: { type: String, required: true },
  predictedUrgency: { type: String, required: true },
  timestamp: { type: Date, default: Date.now }
});

module.exports = mongoose.model('Complaint', ComplaintSchema);
