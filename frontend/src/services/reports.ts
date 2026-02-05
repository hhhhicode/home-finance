import api from './api';
import type {
  MonthlyTrend,
  CategoryRatio,
  BudgetVsActual,
  BudgetVsActualResponse,
  AssetForecastResponse
} from '../types';

interface MonthlyTrendResponse {
  base_currency: string;
  data: MonthlyTrend[];
}

interface CategoryRatioResponse {
  base_currency: string;
  total_expense: number;
  data: CategoryRatio[];
}

export const reportService = {
  async getMonthlyTrend(months = 12, baseCurrency = 'KRW'): Promise<MonthlyTrend[]> {
    const response = await api.get<MonthlyTrendResponse>(
      `/reports/monthly-trend?months=${months}&base_currency=${baseCurrency}`
    );
    return response.data.data;
  },

  async getCategoryRatio(yearMonth?: string, baseCurrency = 'KRW'): Promise<CategoryRatio[]> {
    const params = new URLSearchParams({ base_currency: baseCurrency });
    if (yearMonth) params.append('year_month', yearMonth);
    const response = await api.get<CategoryRatioResponse>(`/reports/category-ratio?${params}`);
    return response.data.data;
  },

  async getBudgetVsActual(yearMonth: string, baseCurrency = 'KRW'): Promise<BudgetVsActual[]> {
    const response = await api.get<BudgetVsActualResponse>(
      `/reports/budget-vs-actual?year_month=${yearMonth}&base_currency=${baseCurrency}`
    );

    // Transform backend response to UI-friendly format
    const { total_budget, by_category } = response.data;
    const result: BudgetVsActual[] = [];

    // Add total budget first if it has a budget set
    if (total_budget.budget_amount > 0) {
      result.push({
        category_id: null,
        category_name: '총 예산',
        budgeted: Number(total_budget.budget_amount),
        actual: Number(total_budget.actual_amount),
        difference: Number(total_budget.difference),
        is_over: total_budget.is_over_budget,
      });
    }

    // Add category budgets
    for (const item of by_category) {
      result.push({
        category_id: item.category_id,
        category_name: item.category_name || 'Unknown',
        budgeted: Number(item.budget_amount),
        actual: Number(item.actual_amount),
        difference: Number(item.difference),
        is_over: item.is_over_budget,
      });
    }

    return result;
  },

  async getAssetForecast(months = 12, baseCurrency = 'KRW'): Promise<AssetForecastResponse> {
    const response = await api.get<AssetForecastResponse>(
      `/reports/asset-forecast?months=${months}&base_currency=${baseCurrency}`
    );
    return response.data;
  },
};
