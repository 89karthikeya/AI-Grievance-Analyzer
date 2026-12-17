import React, { useState } from "react";
import axios from "axios";

const ComplaintForm = () => {
  const [complaintText, setComplaintText] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const response = await axios.post("http://localhost:5000/api/ai/analyze", {
        complaintText,
      });
      setResult(response.data);
    } catch (err) {
      setError("Failed to analyze the complaint.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto p-6 bg-white shadow-lg rounded-xl mt-10">
      <h1 className="text-2xl font-semibold text-center text-gray-800 mb-6">
        📝 AI Grievance Analyzer
      </h1>

      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <textarea
          className="p-4 border border-gray-300 rounded-md min-h-[150px] focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Enter complaint text here..."
          value={complaintText}
          onChange={(e) => setComplaintText(e.target.value)}
          required
        />

        <button
          type="submit"
          className="bg-blue-600 text-white py-2 px-6 rounded-md hover:bg-blue-700 transition duration-300"
        >
          {loading ? "Analyzing..." : "Submit"}
        </button>
      </form>

      {error && (
        <p className="mt-4 text-red-600 font-medium text-center">{error}</p>
      )}

      {result && (
        <div className="mt-8 bg-gray-50 p-4 rounded-lg border">
          <h2 className="text-xl font-bold text-gray-700 mb-2">📌 Claim Analysis</h2>
          <p><strong>Victim:</strong> {result.claim_analysis?.victim || "N/A"}</p>
          <p><strong>Accused:</strong> {result.claim_analysis?.accused || "N/A"}</p>

          {Array.isArray(result.claim_analysis?.claims) && result.claim_analysis.claims.length > 0 ? (
            <ul className="list-disc ml-5 mt-2">
              {result.claim_analysis.claims.map((c, idx) => (
                <li key={idx}>
                  <strong>{c.category}:</strong> {c.claim}
                </li>
              ))}
            </ul>
          ) : (
            <p className="mt-2 text-gray-500">No claims were identified in the complaint.</p>
          )}

          <h2 className="text-xl font-bold text-gray-700 mt-6 mb-2">⚖️ Legal Analysis</h2>
          <p><strong>Nature:</strong> {result.legal_analysis?.case_nature || "N/A"}</p>
          <p><strong>Severity:</strong> {result.legal_analysis?.crime_degree || "N/A"}</p>
          <p>
            <strong>IPC Sections:</strong>{" "}
            {Array.isArray(result.legal_analysis?.ipc_sections)
              ? result.legal_analysis.ipc_sections.join(", ")
              : "N/A"}
          </p>
          <p className="mt-2 text-gray-700">
            {result.legal_analysis?.summary || "No summary provided."}
          </p>
        </div>
      )}
    </div>
  );
};

export default ComplaintForm;




