import { useState, useEffect, useCallback } from 'react';
import { transactionService } from '../services/transactions';
import { categoryService } from '../services/categories';
import type { Transaction, TransactionFilters, TransactionCreate, Category } from '../types';

export function useTransactions(initialFilters?: TransactionFilters) {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [total, setTotal] = useState(0);
  const [filters, setFilters] = useState<TransactionFilters>(initialFilters || {});
  const [page, setPage] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchTransactions = useCallback(async () => {
    setIsLoading(true);
    try {
      const response = await transactionService.getAll(filters, page * 20, 20);
      setTransactions(response.items);
      setTotal(response.total);
      setError(null);
    } catch {
      setError('거래 내역을 불러오지 못했습니다.');
    } finally {
      setIsLoading(false);
    }
  }, [filters, page]);

  const fetchCategories = useCallback(async () => {
    try {
      const cats = await categoryService.getAll();
      setCategories(cats);
    } catch {
      console.error('Failed to fetch categories');
    }
  }, []);

  useEffect(() => {
    fetchTransactions();
  }, [fetchTransactions]);

  useEffect(() => {
    fetchCategories();
  }, [fetchCategories]);

  const createTransaction = async (data: TransactionCreate) => {
    await transactionService.create(data);
    await fetchTransactions();
  };

  const updateTransaction = async (id: string, data: Partial<TransactionCreate>) => {
    await transactionService.update(id, data);
    await fetchTransactions();
  };

  const deleteTransaction = async (id: string) => {
    await transactionService.delete(id);
    await fetchTransactions();
  };

  return {
    transactions,
    categories,
    total,
    filters,
    setFilters,
    page,
    setPage,
    isLoading,
    error,
    createTransaction,
    updateTransaction,
    deleteTransaction,
    refetch: fetchTransactions,
  };
}
