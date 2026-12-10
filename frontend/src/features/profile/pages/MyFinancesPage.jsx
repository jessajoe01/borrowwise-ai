import React, { useState } from 'react';
import { useFinancialProfile } from '../hooks/useFinancialProfile';
import { useExpenses } from '../hooks/useExpenses';
import FinancialProfileForm from '../components/FinancialProfileForm';
import ExpenseForm from '../components/ExpenseForm';
import ExpenseCategoryList from '../components/ExpenseCategoryList';

export default function MyFinancesPage() {
  const { profile, loading: profileLoading, saving, saveProfile, refresh } = useFinancialProfile();
  const { expenses, loading: expensesLoading, addExpense, editExpense, removeExpense } = useExpenses();
  const [editingExpense, setEditingExpense] = useState(null);

  const handleExpenseSubmit = async (payload) => {
    if (editingExpense) {
      await editExpense(editingExpense.id, payload);
      setEditingExpense(null);
    } else {
      await addExpense(payload);
    }
    await refresh(); // Sync dashboard metrics after expense changes
  };

  const handleDeleteExpense = async (id) => {
    await removeExpense(id);
    await refresh();
  };

  return (
    <div className="max-w-5xl mx-auto p-6 space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">My Finances</h1>
        <p className="text-sm text-slate-500">
          Maintain accurate income, savings, and expense details for reliable AI assessments.
        </p>
      </div>

      {profileLoading ? (
        <div className="text-slate-500">Loading financial profile...</div>
      ) : (
        <FinancialProfileForm initialData={profile} onSave={saveProfile} saving={saving} />
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
        <ExpenseForm
          editingExpense={editingExpense}
          onSubmit={handleExpenseSubmit}
          onCancelEdit={() => setEditingExpense(null)}
        />

        <ExpenseCategoryList
          expenses={expenses}
          loading={expensesLoading}
          onEdit={(exp) => setEditingExpense(exp)}
          onDelete={handleDeleteExpense}
        />
      </div>
    </div>
  );
}