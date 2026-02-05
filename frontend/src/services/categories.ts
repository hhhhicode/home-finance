import api from './api';
import type { Category, TransactionType } from '../types';

interface CategoryCreate {
  name: string;
  type: TransactionType;
  icon?: string;
}

export const categoryService = {
  async getAll(type?: TransactionType): Promise<Category[]> {
    const params = type ? `?type=${type}` : '';
    const response = await api.get<Category[]>(`/categories${params}`);
    return response.data;
  },

  async create(data: CategoryCreate): Promise<Category> {
    const response = await api.post<Category>('/categories', data);
    return response.data;
  },

  async update(id: string, data: Partial<CategoryCreate>): Promise<Category> {
    const response = await api.put<Category>(`/categories/${id}`, data);
    return response.data;
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/categories/${id}`);
  },
};
