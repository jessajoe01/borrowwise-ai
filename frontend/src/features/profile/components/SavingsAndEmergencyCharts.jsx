import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  PieChart,
  Pie,
  Cell,
  Legend,
} from 'recharts';

const COLORS = ['#4f46e5', '#f59e0b', '#10b981', '#ef4444'];

export default function SavingsAndEmergencyCharts({ profile, expenses = [] }) {
  const income = Number(profile?.monthly_income ?? 0);
  const totalExpenses = Number(profile?.monthly_expenses ?? 0);
  const existingEmi = Number(profile?.monthly_existing_emi ?? 0);
  const surplus = Math.max(0, income - totalExpenses - existingEmi);

  const cashflowData = [
    { name: 'Income', amount: income },
    { name: 'Expenses', amount: totalExpenses },
    { name: 'Existing EMIs', amount: existingEmi },
    { name: 'Surplus', amount: surplus },
  ];

  const categoryData =
    expenses.length > 0
      ? expenses.map((e) => ({ name: e.category, value: Number(e.amount) }))
      : [
          { name: 'Essential Expenses', value: Number(profile?.essential_monthly_expenses ?? 0) },
          {
            name: 'Non-Essential Expenses',
            value: Math.max(0, totalExpenses - Number(profile?.essential_monthly_expenses ?? 0)),
          },
        ].filter((item) => item.value > 0);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      {/* Cash Flow Breakdown Bar Chart */}
      <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
        <h3 className="text-base font-semibold text-slate-800 mb-4">Monthly Cash Flow Breakdown (₹)</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={cashflowData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip formatter={(value) => `₹${Number(value).toLocaleString('en-IN')}`} />
              <Bar dataKey="amount" fill="#4f46e5" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Expense Distribution Pie Chart */}
      <div className="bg-white p-6 rounded-xl shadow-sm border border-slate-200">
        <h3 className="text-base font-semibold text-slate-800 mb-4">Expense Allocation</h3>
        <div className="h-64">
          {categoryData.length === 0 ? (
            <div className="h-full flex items-center justify-center text-sm text-slate-400">
              Add expenses in "My Finances" to visualize allocation.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={categoryData} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                  {categoryData.map((_, idx) => (
                    <Cell key={`cell-${idx}`} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `₹${Number(value).toLocaleString('en-IN')}`} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>
    </div>
  );
}