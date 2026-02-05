import { useState, useEffect } from 'react';
import { assetService } from '../services/assets';
import { reportService } from '../services/reports';
import { transactionService } from '../services/transactions';
import type { AssetSummary, MonthlyTrend, CategoryRatio, Transaction } from '../types';

interface DashboardData {
  assetSummary: AssetSummary | null;
  monthlyTrend: MonthlyTrend[];
  categoryRatio: CategoryRatio[];
  recentTransactions: Transaction[];
  isLoading: boolean;
  error: string | null;
}

export function useDashboard(): DashboardData {
  const [data, setData] = useState<DashboardData>({
    assetSummary: null,
    monthlyTrend: [],
    categoryRatio: [],
    recentTransactions: [],
    isLoading: true,
    error: null,
  });

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [assetSummary, monthlyTrend, categoryRatio, transactions] = await Promise.all([
          assetService.getSummary(),
          reportService.getMonthlyTrend(6),
          reportService.getCategoryRatio(),
          transactionService.getAll({}, 0, 5),
        ]);

        setData({
          assetSummary,
          monthlyTrend,
          categoryRatio,
          recentTransactions: transactions.items,
          isLoading: false,
          error: null,
        });
      } catch {
        setData(prev => ({ ...prev, isLoading: false, error: '데이터를 불러오지 못했습니다.' }));
      }
    };

    fetchData();
  }, []);

  return data;
}
