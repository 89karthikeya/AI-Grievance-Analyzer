import React, { useState } from "react";
import ComplaintForm from "./components/ComplaintForm";
import IOReportEvaluator from "./components/IOReportEvaluator";
import ChecklistGenerator from "./components/ChecklistGenerator";
import PetitionStatusDecider from "./components/PetitionStatusDecider"; // ✅ NEW

function App() {
  const [activeTab, setActiveTab] = useState("analyzer");

  return (
    <div className="bg-gray-100 min-h-screen p-4">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold text-center mb-6 text-blue-800">
          🚔 AI Grievance Redressal System
        </h1>

        <div className="flex justify-center gap-4 mb-8 flex-wrap">
          <button
            onClick={() => setActiveTab("analyzer")}
            className={`py-2 px-4 rounded-md font-medium ${
              activeTab === "analyzer"
                ? "bg-blue-600 text-white"
                : "bg-white border border-blue-600 text-blue-600"
            }`}
          >
            Analyze Complaint
          </button>

          <button
            onClick={() => setActiveTab("evaluator")}
            className={`py-2 px-4 rounded-md font-medium ${
              activeTab === "evaluator"
                ? "bg-green-600 text-white"
                : "bg-white border border-green-600 text-green-600"
            }`}
          >
            Evaluate IO Report
          </button>

          <button
            onClick={() => setActiveTab("checklist")}
            className={`py-2 px-4 rounded-md font-medium ${
              activeTab === "checklist"
                ? "bg-purple-600 text-white"
                : "bg-white border border-purple-600 text-purple-600"
            }`}
          >
            Evidence Checklist
          </button>

          <button
            onClick={() => setActiveTab("decider")}
            className={`py-2 px-4 rounded-md font-medium ${
              activeTab === "decider"
                ? "bg-indigo-600 text-white"
                : "bg-white border border-indigo-600 text-indigo-600"
            }`}
          >
            Decide Petition Status
          </button>
        </div>

        {/* Render the selected component based on tab */}
        {activeTab === "analyzer" && <ComplaintForm />}
        {activeTab === "evaluator" && <IOReportEvaluator />}
        {activeTab === "checklist" && <ChecklistGenerator />}
        {activeTab === "decider" && <PetitionStatusDecider />}
      </div>
    </div>
  );
}

export default App;

