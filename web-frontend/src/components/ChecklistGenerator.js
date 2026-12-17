import React, { useState } from "react";
import axios from "axios";

const ChecklistGenerator = () => {
  const [complaintText, setComplaintText] = useState("");
  const [checklists, setChecklists] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setChecklists([]);
    try {
      // Step 1: Extract claims
      const analyzeRes = await axios.post("http://localhost:5000/api/ai/analyze", {
        complaintText,
      });

      const claims = analyzeRes.data?.claim_analysis?.claims?.map((c) => c.claim);
      if (!claims || claims.length === 0) {
        alert("No claims found in the complaint.");
        setLoading(false);
        return;
      }

      // Step 2: Generate checklist
      const checklistRes = await axios.post("http://localhost:5000/api/ai/checklist", {
        claims,
      });

      const data = checklistRes.data?.checklists;
      setChecklists(Array.isArray(data) ? data : []);
    } catch (err) {
      console.error("Checklist generation error:", err.message);
      alert("Failed to generate checklist.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white p-6 rounded shadow-md max-w-3xl mx-auto mt-8">
      <h2 className="text-2xl font-semibold mb-4 text-center text-blue-800">
        🧾 Evidence Checklist Generator
      </h2>

      <form onSubmit={handleSubmit} className="space-y-4">
        <textarea
          className="w-full p-3 border rounded"
          rows={4}
          placeholder="Enter full complaint text..."
          value={complaintText}
          onChange={(e) => setComplaintText(e.target.value)}
          required
        />
        <button
          type="submit"
          className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
        >
          {loading ? "Generating..." : "Generate Checklist"}
        </button>
      </form>

      {checklists.length > 0 && (
        <div className="mt-6">
          <h3 className="text-xl font-medium mb-2">Checklist by Category</h3>
          {checklists.map((item, idx) => (
            <div key={idx} className="mb-4 border-l-4 border-green-400 pl-4">
              <h4 className="font-bold text-green-700">{item.category}</h4>
              <ul className="list-disc list-inside text-gray-700">
                {item.steps?.map((step, i) => (
                  <li key={i}>{step}</li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ChecklistGenerator;




