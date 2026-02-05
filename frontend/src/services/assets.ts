import api from './api';
import type { Asset, AssetCreate, AssetSummary } from '../types';

export const assetService = {
  async getAll(): Promise<Asset[]> {
    const response = await api.get<Asset[]>('/assets');
    return response.data;
  },

  async getSummary(baseCurrency = 'KRW'): Promise<AssetSummary> {
    const response = await api.get<AssetSummary>(`/assets/summary?base_currency=${baseCurrency}`);
    return response.data;
  },

  async getById(id: string): Promise<Asset> {
    const response = await api.get<Asset>(`/assets/${id}`);
    return response.data;
  },

  async create(data: AssetCreate): Promise<Asset> {
    const response = await api.post<Asset>('/assets', data);
    return response.data;
  },

  async update(id: string, data: Partial<AssetCreate>): Promise<Asset> {
    const response = await api.put<Asset>(`/assets/${id}`, data);
    return response.data;
  },

  async delete(id: string): Promise<void> {
    await api.delete(`/assets/${id}`);
  },
};
