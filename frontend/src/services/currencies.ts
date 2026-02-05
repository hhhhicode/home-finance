import api from './api';
import type { Currency } from '../types';

export const currencyService = {
  async getAll(): Promise<Currency[]> {
    const response = await api.get<Currency[]>('/currencies');
    return response.data;
  },

  async updateRate(code: string, rate: number): Promise<Currency> {
    const response = await api.put<Currency>(`/currencies/${code}/rate`, { exchange_rate: rate });
    return response.data;
  },
};
