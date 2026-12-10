import React from 'react';
import { Link } from 'react-router-dom';
import { useFinancialProfile } from '../hooks/useFinancialProfile';
import { useExpenses } from '../hooks/useExpenses';
import SurplusSummaryCards from '../components/SurplusSummaryCards';
import SavingsAndEmergencyCharts from '../components/SavingsAndEmergencyCharts';

export default function DashboardPage() {
  const { profile, dashboard, loading, error } = useFinancialProfile();
  const { expenses } = useExpenses();

  if (loading) {
    return <div className="p-8 text-slate-500">Loading your financial dashboard...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Your finances</h1>
          <p className="text-sm text-slate-500">
            See what comes in, what goes out, and what is left each month.
          </p>
        </div>
        <div className="flex gap-3">
          <Link
            to="/my-finances"
            className="px-4 py-2 text-sm font-medium bg-slate-900 text-white rounded-lg hover:bg-slate-800"
          >
            Update finances
          </Link>
          <Link
            to="/simulator"
            className="px-4 py-2 text-sm font-medium bg-indigo-600 text-white rounded-lg hover:bg-indigo-700"
          >
            Simulate a loan
          </Link>
        </div>
      </div>

      {error && (
        <div className="p-4 text-sm text-amber-800 bg-amber-50 border border-amber-200 rounded-lg">
          {error} — Please complete your financial profile in{' '}
          <Link to="/my-finances" className="underline font-medium">
            Update finances
          </Link>
          .
        </div>
      )}

      <SurplusSummaryCards profile={profile} dashboard={dashboard} />

      <SavingsAndEmergencyCharts profile={profile} expenses={expenses} />

      <p className="text-xs text-slate-400">
        Disclaimer: BorrowWise AI is a personal decision-support tool. Figures reflect your stated profile and do not
        constitute loan approval or financial advice.
      </p>
    </div>
  );
}