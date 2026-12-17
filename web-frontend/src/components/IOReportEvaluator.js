import React, { useState } from "react";
import axios from "axios";

const IOReportEvaluator = () => {
  const [complaintText, setComplaintText] = useState("");
  const [ioReport, setIOReport] = useState("");
  const [loading, setLoading] = useState(false);
  const [evaluation, setEvaluation] = useState(null);
  const [error, setError] = useState("");

  const handleEvaluate = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      const res = await axios.post("http://localhost:5000/api/ai/evaluate-report", {
        complaintText,
        ioReport,
      });
      setEvaluation(res.data);
    } catch (err) {
      setError("Evaluation failed. Please check your input or backend.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto p-6 mt-12 bg-white shadow-lg rounded-xl">
      <h2 className="text-2xl font-semibold text-center mb-6 text-gray-800">👮 IO Report Evaluator</h2>

      <form onSubmit={handleEvaluate} className="flex flex-col gap-4">
        <textarea
          placeholder="Enter the original complaint text..."
          className="p-4 border rounded-md border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-500"
          value={complaintText}
          onChange={(e) => setComplaintText(e.target.value)}
          required
        />

        <textarea
          placeholder="Paste the Investigation Officer's report here..."
          className="p-4 border rounded-md border-gray-300 focus:outline-none focus:ring-2 focus:ring-blue-500"
          value={ioReport}
          onChange={(e) => setIOReport(e.target.value)}
          required
        />

        <button
          type="submit"
          className="bg-green-600 text-white py-2 px-6 rounded-md hover:bg-green-700 transition duration-300"
        >
          {loading ? "Evaluating..." : "Evaluate Report"}
        </button>
      </form>

      {error && <p className="text-red-600 text-center mt-4">{error}</p>}

      {evaluation && (
        <div className="mt-8 bg-gray-50 border p-5 rounded-lg">
          <h3 className="text-xl font-semibold text-gray-700 mb-2">🧾 Evaluation Result</h3>
          <p><strong>Rating:</strong> {evaluation.rating}/5</p>
          <p><strong>Suggested Status:</strong> {evaluation.suggested_status}</p>

          <div className="mt-4">
            <h4 className="font-semibold text-gray-800">Checklist:</h4>
            <ul className="list-disc ml-6 text-gray-700">
              {evaluation.checklist.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </div>

          <div className="mt-4">
            <h4 className="font-semibold text-gray-800">Flaws:</h4>
            <ul className="list-disc ml-6 text-red-700">
              {evaluation.flaws.map((item, idx) => (
                <li key={idx}>{item}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
};

export default IOReportEvaluator;
