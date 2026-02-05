import api from './api';
import type { Budget, BudgetCreate } from '../types';

export const budgetService = {
  async getAll(yearMonth?: string): Promise<Budget[]> {
    const params = yearMonth ? `?year_month=${yearMonth}` : '';
    const response = await api.get<Budget[]>(`/budgets${params}`);
    return response.data;
  },

  async getByMonth(yearMonth: string): Promise<Budget[]> {
    const response = await api.get<Budget[]>(`/budgets/${yearMonth}`);
    return response.data;
  },

  async create(data: BudgetCreate): Promise<Budget> {
    const response = await api.post<Budget>('/budgets', data);
    return response.data;
  },

  async update(id: string, data: Partial<BudgetCreate>): Promise<Budget> {
    const response = await api.put<Budget>(`/budgets/${id}`, data);
    return response.data;
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/budgets/${id}`);
  },
};
