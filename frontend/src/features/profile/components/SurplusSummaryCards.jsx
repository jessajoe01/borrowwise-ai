import React from 'react';

const formatINR = (val) =>
  new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(val || 0);

export default function SurplusSummaryCards({ profile, dashboard }) {
  const income = Number(profile?.monthly_income ?? 0);
  const expenses = Number(profile?.monthly_expenses ?? 0);
  const existingEmi = Number(profile?.monthly_existing_emi ?? 0);
  const savings = Number(profile?.total_savings ?? 0);
  const essentialExpenses = Number(profile?.essential_monthly_expenses ?? 0);

  // Blueprint Section 5 Deterministic Metrics (fallback if dashboard payload is partial)
  const monthlySurplus = dashboard?.monthly_surplus ?? income - expenses - existingEmi;
  const savingsRate =
    dashboard?.savings_rate ?? (income > 0 ? (((income - expenses - existingEmi) / income) * 100).toFixed(1) : null);
  const existingDti =
    dashboard?.existing_dti ?? (income > 0 ? ((existingEmi / income) * 100).toFixed(1) : null);
  const emergencyCoverage =
    dashboard?.emergency_fund_coverage ??
    (essentialExpenses > 0 ? (savings / essentialExpenses).toFixed(1) : null);

  const cards = [
    {
      label: 'Monthly Surplus (Pre-Loan)',
      value: formatINR(monthlySurplus),
      subtext: monthlySurplus < 0 ? 'Negative cash flow pressure' : 'Income − Expenses − Existing EMIs',
      highlight: monthlySurplus < 0 ? 'text-red-600' : 'text-emerald-600',
    },
    {
      label: 'Savings Rate',
      value: savingsRate !== null ? `${savingsRate}%` : 'Unavailable',
      subtext: income === 0 ? 'Requires positive monthly income' : 'Share of monthly income retained',
      highlight: 'text-slate-900',
    },
    {
      label: 'Existing Debt-to-Income (DTI)',
      value: existingDti !== null ? `${existingDti}%` : 'Unavailable',
      subtext: `Existing EMIs: ${formatINR(existingEmi)}/mo`,
      highlight: Number(existingDti) > 40 ? 'text-amber-600' : 'text-slate-900',
    },
    {
      label: 'Emergency-Fund Coverage',
      value: emergencyCoverage !== null ? `${emergencyCoverage} mos` : 'Unavailable',
      subtext: `Liquid Savings: ${formatINR(savings)}`,
      highlight: emergencyCoverage !== null && Number(emergencyCoverage) < 3 ? 'text-amber-600' : 'text-indigo-600',
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card) => (
        <div key={card.label} className="bg-white p-5 rounded-xl shadow-sm border border-slate-200">
          <p className="text-xs font-medium uppercase tracking-wider text-slate-500">{card.label}</p>
          <p className={`text-2xl font-bold mt-2 ${card.highlight}`}>{card.value}</p>
          <p className="text-xs text-slate-500 mt-1">{card.subtext}</p>
        </div>
      ))}
    </div>
  );
}