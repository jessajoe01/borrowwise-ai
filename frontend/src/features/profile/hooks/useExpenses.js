import { useState, useEffect, useCallback } from 'react';
import { expenseService } from '../services/expenseService';

export function useExpenses() {
  const [expenses, setExpenses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchExpenses = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await expenseService.getExpenses();
      setExpenses(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchExpenses();
  }, [fetchExpenses]);

  const addExpense = async (payload) => {
    const created = await expenseService.createExpense(payload);
    setExpenses((prev) => [created, ...prev]);
    return created;
  };

  const editExpense = async (id, payload) => {
    const updated = await expenseService.updateExpense(id, payload);
    setExpenses((prev) => prev.map((item) => (item.id === id ? updated : item)));
    return updated;
  };

  const removeExpense = async (id) => {
    await expenseService.deleteExpense(id);
    setExpenses((prev) => prev.filter((item) => item.id !== id));
  };

  return {
    expenses,
    loading,
    error,
    addExpense,
    editExpense,
    removeExpense,
    refreshExpenses: fetchExpenses,
  };
}