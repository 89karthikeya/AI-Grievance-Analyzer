const express = require('express');
const axios = require('axios');
const router = express.Router();

const SQL_SERVICE_URL = process.env.SQL_SERVICE_URL || 'http://localhost:6006';

// POST a complaint (persisted to SQLite via Python SQL service)
router.post('/', async (req, res) => {
  const { complaintText = '' } = req.body || {};
  if (!String(complaintText).trim()) {
    return res.status(400).json({ error: 'complaintText is required' });
  }

  const lower = String(complaintText).toLowerCase();
  let predictedCategory = 'Civic Issue';
  let predictedUrgency = 'Medium';
  if (lower.includes('theft') || lower.includes('stole') || lower.includes('rob')) {
    predictedCategory = 'Theft';
    predictedUrgency = 'High';
  } else if (lower.includes('assault') || lower.includes('threat') || lower.includes('harass')) {
    predictedCategory = 'Harassment';
    predictedUrgency = 'High';
  } else if (lower.includes('land') || lower.includes('property') || lower.includes('encroach')) {
    predictedCategory = 'Property Dispute';
    predictedUrgency = 'Medium';
  } else if (lower.includes('domestic') || lower.includes('dowry') || lower.includes('husband')) {
    predictedCategory = 'Domestic Violence';
    predictedUrgency = 'High';
  }

  try {
    const sqlRes = await axios.post(`${SQL_SERVICE_URL}/sql/complaints`, {
      complaintText,
      case_nature: predictedUrgency === 'High' ? 'Criminal' : 'Civil',
      crime_degree: predictedUrgency,
      claims: [{ claim: String(complaintText).slice(0, 120), category: predictedCategory }]
    });
    return res.status(201).json(sqlRes.data);
  } catch (err) {
    return res.status(500).json({ error: err.message || 'Failed to save complaint to SQL database' });
  }
});

// GET all complaints from SQLite (SQL LEFT JOIN)
router.get('/', async (_req, res) => {
  try {
    const sqlRes = await axios.get(`${SQL_SERVICE_URL}/sql/complaints`);
    return res.json(sqlRes.data.complaints || []);
  } catch (err) {
    return res.status(500).json({ error: err.message || 'Failed to fetch complaints from SQL database' });
  }
});

module.exports = router;
