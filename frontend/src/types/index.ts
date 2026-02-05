// Enums
export type TransactionType = 'INCOME' | 'EXPENSE';
export type AssetType = 'CASH' | 'STOCK' | 'OTHER';

// Currency
export interface Currency {
  code: string;
  name: string;
  symbol: string;
  exchange_rate: number;
  updated_at: string;
}

// User
export interface User {
  id: string;
  default_currency: string;
  created_at: string;
}

// Category
export interface Category {
  id: string;
  user_id: string | null;
  name: string;
  type: TransactionType;
  is_system: boolean;
  icon: string | null;
  created_at: string;
}

// Transaction
export interface Transaction {
  id: string;
  user_id: string;
  category_id: string;
  category?: Category;
  type: TransactionType;
  amount: number;
  currency_code: string;
  date: string;
  memo: string | null;
  is_fixed: boolean;
  created_at: string;
  updated_at: string;
}

export interface TransactionCreate {
  category_id: string;
  type: TransactionType;
  amount: number;
  currency_code: string;
  date: string;
  memo?: string;
  is_fixed?: boolean;
}

export type TransactionUpdate = Partial<TransactionCreate>;

export interface TransactionFilters {
  type?: TransactionType;
  category_id?: string;
  start_date?: string;
  end_date?: string;
  is_fixed?: boolean;
  currency_code?: string;
}

// Budget
export interface Budget {
  id: string;
  user_id: string;
  category_id: string | null;
  category?: Category;
  year_month: string;
  amount: number;
  currency_code: string;
  created_at: string;
  updated_at: string;
}

export interface BudgetCreate {
  category_id?: string;
  year_month: string;
  amount: number;
  currency_code: string;
}

// Asset
export interface Asset {
  id: string;
  user_id: string;
  name: string;
  type: AssetType;
  current_value: number;
  currency_code: string;
  annual_rate: number;
  memo: string | null;
  created_at: string;
  updated_at: string;
}

export interface AssetCreate {
  name: string;
  type: AssetType;
  current_value: number;
  currency_code: string;
  annual_rate?: number;
  memo?: string;
}

export interface AssetSummary {
  total_value: number;
  base_currency: string;
  by_type: Record<AssetType, number>;
  by_currency: Record<string, number>;
}

// Auth
export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface LoginRequest {
  user_id: string;
  pin: string;
}

export interface RegisterRequest {
  pin: string;
  default_currency?: string;
}

export interface RegisterResponse {
  id: string;
  default_currency: string;
  created_at: string;
}

// Reports
export interface MonthlyTrend {
  year_month: string;
  total_income: number;
  total_expense: number;
  net: number;
}

export interface CategoryRatio {
  category_id: string;
  category_name: string;
  amount: number;
  percentage: number;
}

export interface BudgetVsActualItem {
  category_id: string | null;
  category_name: string | null;
  budget_amount: number;
  actual_amount: number;
  difference: number;
  percentage_used: number;
  is_over_budget: boolean;
}

export interface BudgetVsActualResponse {
  year_month: string;
  base_currency: string;
  total_budget: BudgetVsActualItem;
  by_category: BudgetVsActualItem[];
}

// Simplified version for UI
export interface BudgetVsActual {
  category_id: string | null;
  category_name: string;
  budgeted: number;
  actual: number;
  difference: number;
  is_over: boolean;
}

export interface AssetForecast {
  month: number;
  projected_assets: number;
}

export interface AssetForecastResponse {
  base_currency: string;
  current_total_assets: number;
  forecast_months: number;
  monthly_fixed_income: number;
  monthly_fixed_expense: number;
  monthly_avg_variable_expense: number;
  forecasts: AssetForecast[];
}

// Pagination
export interface PaginatedResponse<T> {
  items: T[];
  total: number;
}

// API Error
export interface ApiError {
  detail: string;
}
