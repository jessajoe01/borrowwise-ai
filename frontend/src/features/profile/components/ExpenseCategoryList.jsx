import React from 'react';

const formatINR = (val) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(val || 0);

export default function ExpenseCategoryList({ expenses, loading, onEdit, onDelete }) {
  if (loading) {
    return <div className="p-6 bg-white rounded-xl border border-slate-200 text-slate-500">Loading expenses...</div>;
  }

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
      <div className="px-6 py-4 border-b border-slate-200 flex justify-between items-center">
        <h3 className="text-lg font-semibold text-slate-800">Recorded Expense Categories</h3>
        <span className="text-sm text-slate-500">{expenses.length} item(s)</span>
      </div>

      {expenses.length === 0 ? (
        <p className="p-6 text-sm text-slate-500">No expense items added yet. Add your recurring expenses above.</p>
      ) : (
        <div className="divide-y divide-slate-100">
          {expenses.map((expense) => (
            <div key={expense.id} className="px-6 py-4 flex items-center justify-between hover:bg-slate-50">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-medium text-slate-800">{expense.category}</span>
                  <span
                    className={`text-xs px-2 py-0.5 rounded-full ${
                      expense.is_essential
                        ? 'bg-amber-100 text-amber-800'
                        : 'bg-slate-100 text-slate-600'
                    }`}
                  >
                    {expense.is_essential ? 'Essential' : 'Discretionary'}
                  </span>
                </div>
                {expense.notes && <p className="text-xs text-slate-500 mt-0.5">{expense.notes}</p>}
              </div>

              <div className="flex items-center gap-4">
                <span className="font-semibold text-slate-900">{formatINR(expense.amount)}</span>
                <button
                  onClick={() => onEdit(expense)}
                  className="text-sm text-indigo-600 hover:text-indigo-800 font-medium"
                >
                  Edit
                </button>
                <button
                  onClick={() => onDelete(expense.id)}
                  className="text-sm text-red-600 hover:text-red-800 font-medium"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}