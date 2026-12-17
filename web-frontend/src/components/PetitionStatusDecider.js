import React, { useState } from "react";
import axios from "axios";

const PetitionStatusDecider = () => {
  const [complaintText, setComplaintText] = useState("");
  const [ioReport, setIoReport] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      const response = await axios.post("http://localhost:5000/api/ai/decide-status", {
        complaintText,
        ioReport
      });
      setResult(response.data);
    } catch (err) {
      console.error("Status decider error:", err.message);
      alert("Failed to determine petition status.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white p-6 rounded shadow-md max-w-3xl mx-auto mt-8">
      <h2 className="text-2xl font-semibold mb-4 text-center text-blue-800">
        🧠 Petition Status Decider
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
        <textarea
          className="w-full p-3 border rounded"
          rows={4}
          placeholder="Enter IO's report..."
          value={ioReport}
          onChange={(e) => setIoReport(e.target.value)}
          required
        />
        <button
          type="submit"
          className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
        >
          {loading ? "Analyzing..." : "Decide Status"}
        </button>
      </form>

      {result && (
        <div className="mt-6 bg-gray-50 p-4 rounded border-l-4 border-blue-500">
          <h3 className="text-xl font-bold text-gray-700 mb-2">
            📝 Decision:
          </h3>
          <p><strong>Status:</strong> {result.status}</p>
          <p><strong>Explanation:</strong> {result.explanation}</p>
        </div>
      )}
    </div>
  );
};

export default PetitionStatusDecider;
