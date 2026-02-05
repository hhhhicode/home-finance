import api from './api';
import type { Transaction, TransactionCreate, TransactionUpdate, TransactionFilters, PaginatedResponse } from '../types';

export const transactionService = {
  async getAll(
    filters?: TransactionFilters,
    skip = 0,
    limit = 50
  ): Promise<PaginatedResponse<Transaction>> {
    const params = new URLSearchParams();
    params.append('skip', skip.toString());
    params.append('limit', limit.toString());

    if (filters?.type) params.append('type', filters.type);
    if (filters?.category_id) params.append('category_id', filters.category_id);
    if (filters?.start_date) params.append('start_date', filters.start_date);
    if (filters?.end_date) params.append('end_date', filters.end_date);
    if (filters?.is_fixed !== undefined) params.append('is_fixed', filters.is_fixed.toString());
    if (filters?.currency_code) params.append('currency_code', filters.currency_code);

    const response = await api.get<PaginatedResponse<Transaction>>(`/transactions?${params}`);
    return response.data;
  },

  async getFixed(): Promise<Transaction[]> {
    const response = await api.get<Transaction[]>('/transactions/fixed');
    return response.data;
  },

  async getById(id: string): Promise<Transaction> {
    const response = await api.get<Transaction>(`/transactions/${id}`);
    return response.data;
  },

  async create(data: TransactionCreate): Promise<Transaction> {
    const response = await api.post<Transaction>('/transactions', data);
    return response.data;
  },

  async update(id: string, data: TransactionUpdate): Promise<Transaction> {
    const response = await api.put<Transaction>(`/transactions/${id}`, data);
    return response.data;
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/transactions/${id}`);
  },
};
