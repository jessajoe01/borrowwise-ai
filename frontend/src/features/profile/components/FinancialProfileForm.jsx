import React, { useState, useEffect } from 'react';

export default function FinancialProfileForm({ initialData, onSave, saving }) {
  const [formData, setFormData] = useState({
    monthly_income: '',
    monthly_expenses: '',
    monthly_existing_emi: '',
    total_savings: '',
    essential_monthly_expenses: '',
  });
  const [validationError, setValidationError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');

  useEffect(() => {
    if (initialData) {
      setFormData({
        monthly_income: initialData.monthly_income ?? '',
        monthly_expenses: initialData.monthly_expenses ?? '',
        monthly_existing_emi: initialData.monthly_existing_emi ?? '',
        total_savings: initialData.total_savings ?? '',
        essential_monthly_expenses: initialData.essential_monthly_expenses ?? '',
      });
    }
  }, [initialData]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    setValidationError('');
    setSuccessMsg('');
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const numericPayload = {
      monthly_income: Number(formData.monthly_income),
      monthly_expenses: Number(formData.monthly_expenses),
      monthly_existing_emi: Number(formData.monthly_existing_emi || 0),
      total_savings: Number(formData.total_savings || 0),
      essential_monthly_expenses: Number(formData.essential_monthly_expenses || 0),
    };

    // Reject negative inputs per Blueprint Section 5 & 12
    const hasNegative = Object.values(numericPayload).some((val) => Number.isNaN(val) || val < 0);
    if (hasNegative) {
      setValidationError('All financial values must be zero or positive numbers.');
      return;
    }

    if (numericPayload.essential_monthly_expenses > numericPayload.monthly_expenses) {
      setValidationError('Essential monthly expenses cannot exceed total monthly expenses.');
      return;
    }

    try {
      await onSave(numericPayload);
      setSuccessMsg('Financial profile saved successfully.');
    } catch (err) {
      setValidationError(err.message);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white p-6 rounded-xl shadow-sm border border-slate-200 space-y-4">
      <h2 className="text-lg font-semibold text-slate-800">Monthly Financial Profile (INR ₹)</h2>

      {validationError && (
        <div className="p-3 text-sm text-red-700 bg-red-50 border border-red-200 rounded-lg">
          {validationError}
        </div>
      )}
      {successMsg && (
        <div className="p-3 text-sm text-emerald-700 bg-emerald-50 border border-emerald-200 rounded-lg">
          {successMsg}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Monthly Income (₹) *</label>
          <input
            type="number"
            name="monthly_income"
            min="0"
            step="100"
            required
            value={formData.monthly_income}
            onChange={handleChange}
            placeholder="e.g., 40000"
            className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Total Monthly Expenses (₹) *</label>
          <input
            type="number"
            name="monthly_expenses"
            min="0"
            step="100"
            required
            value={formData.monthly_expenses}
            onChange={handleChange}
            placeholder="e.g., 22000"
            className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Essential Monthly Expenses (₹)</label>
          <input
            type="number"
            name="essential_monthly_expenses"
            min="0"
            step="100"
            value={formData.essential_monthly_expenses}
            onChange={handleChange}
            placeholder="e.g., 15000 (Used for emergency coverage)"
            className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Existing Monthly EMIs (₹)</label>
          <input
            type="number"
            name="monthly_existing_emi"
            min="0"
            step="100"
            value={formData.monthly_existing_emi}
            onChange={handleChange}
            placeholder="e.g., 3000"
            className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
          />
        </div>

        <div className="md:col-span-2">
          <label className="block text-sm font-medium text-slate-700 mb-1">Liquid / Emergency Savings (₹)</label>
          <input
            type="number"
            name="total_savings"
            min="0"
            step="500"
            value={formData.total_savings}
            onChange={handleChange}
            placeholder="e.g., 30000"
            className="w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-indigo-500 outline-none"
          />
        </div>
      </div>

      <button
        type="submit"
        disabled={saving}
        className="px-5 py-2.5 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 disabled:opacity-50 transition"
      >
        {saving ? 'Saving Profile...' : 'Save Financial Profile'}
      </button>
    </form>
  );
}