import React, { useState, useEffect } from 'react';

const DEFAULT_CATEGORIES = ['Housing & Rent', 'Food & Groceries', 'Utilities', 'Transport', 'Healthcare', 'Other'];

export default function ExpenseForm({ editingExpense, onSubmit, onCancelEdit }) {
  const [category, setCategory] = useState(DEFAULT_CATEGORIES[0]);
  const [amount, setAmount] = useState('');
  const [isEssential, setIsEssential] = useState(true);
  const [notes, setNotes] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (editingExpense) {
      setCategory(editingExpense.category || DEFAULT_CATEGORIES[0]);
      setAmount(editingExpense.amount ?? '');
      setIsEssential(Boolean(editingExpense.is_essential));
      setNotes(editingExpense.notes || '');
    } else {
      setCategory(DEFAULT_CATEGORIES[0]);
      setAmount('');
      setIsEssential(true);
      setNotes('');
    }
  }, [editingExpense]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const numericAmount = Number(amount);
    if (Number.isNaN(numericAmount) || numericAmount < 0) {
      setError('Expense amount cannot be negative.');
      return;
    }

    setSubmitting(true);
    setError('');
    try {
      await onSubmit({
        category,
        amount: numericAmount,
        is_essential: isEssential,
        notes: notes.trim(),
      });
      if (!editingExpense) {
        setAmount('');
        setNotes('');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="bg-white p-6 rounded-xl shadow-sm border border-slate-200 space-y-4">
      <div className="flex justify-between items-center">
        <h3 className="text-lg font-semibold text-slate-800">
          {editingExpense ? 'Edit Expense' : 'Add Monthly Expense'}
        </h3>
        {editingExpense && (
          <button type="button" onClick={onCancelEdit} className="text-sm text-slate-500 hover:text-slate-700">
            Cancel Edit
          </button>
        )}
      </div>

      {error && <p className="text-sm text-red-600">{error}</p>}

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Category</label>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg bg-white outline-none focus:ring-2 focus:ring-indigo-500"
          >
            {DEFAULT_CATEGORIES.map((cat) => (
              <option key={cat} value={cat}>
                {cat}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Monthly Amount (₹)</label>
          <input
            type="number"
            min="0"
            step="50"
            required
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            placeholder="e.g., 5000"
            className="w-full px-3 py-2 border border-slate-300 rounded-lg outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
      </div>

      <div className="flex items-center justify-between gap-4">
        <label className="flex items-center gap-2 text-sm text-slate-700 cursor-pointer">
          <input
            type="checkbox"
            checked={isEssential}
            onChange={(e) => setIsEssential(e.target.checked)}
            className="rounded text-indigo-600 focus:ring-indigo-500"
          />
          Mark as Essential Expense
        </label>

        <input
          type="text"
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Optional note..."
          className="flex-1 max-w-xs px-3 py-1.5 text-sm border border-slate-300 rounded-lg outline-none"
        />
      </div>

      <button
        type="submit"
        disabled={submitting}
        className="px-4 py-2 bg-slate-900 text-white text-sm font-medium rounded-lg hover:bg-slate-800 disabled:opacity-50"
      >
        {submitting ? 'Saving...' : editingExpense ? 'Update Expense' : 'Add Expense'}
      </button>
    </form>
  );
}