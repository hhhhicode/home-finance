import { Link } from 'react-router-dom';
import { PageContainer } from '../components/layout';
import { Card, CardContent, CardHeader, CardTitle, Badge, EmptyState } from '../components/ui';
import { TrendChart, CategoryPieChart } from '../components/charts';
import { useDashboard } from '../hooks/useDashboard';
import {
  TrendingUp, TrendingDown, Wallet, ArrowRight,
  Receipt, AlertCircle, Loader2
} from 'lucide-react';
import { format } from 'date-fns';
import { ko } from 'date-fns/locale';

export function DashboardPage() {
  const { assetSummary, monthlyTrend, categoryRatio, recentTransactions, isLoading, error } = useDashboard();

  if (isLoading) {
    return (
      <PageContainer title="대시보드">
        <div className="flex items-center justify-center h-64">
          <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
        </div>
      </PageContainer>
    );
  }

  if (error) {
    return (
      <PageContainer title="대시보드">
        <EmptyState
          icon={AlertCircle}
          title="오류가 발생했습니다"
          description={error}
        />
      </PageContainer>
    );
  }

  const currentMonth = monthlyTrend[monthlyTrend.length - 1];
  const formatCurrency = (value: number) => `₩${value.toLocaleString()}`;

  return (
    <PageContainer title="대시보드">
      <div className="space-y-4 md:space-y-6">
        {/* Asset Summary Card */}
        <Card className="bg-gradient-to-br from-primary-600 to-primary-700 border-0">
          <CardContent className="p-5">
            <div className="flex items-center justify-between mb-4">
              <span className="text-primary-100 text-sm font-medium">총 자산</span>
              <Wallet className="w-5 h-5 text-primary-200" />
            </div>
            <p className="text-3xl font-bold text-white mb-4">
              {formatCurrency(assetSummary?.total_value || 0)}
            </p>
            <div className="flex gap-4 text-sm">
              <div className="flex items-center gap-1.5">
                <div className="w-2 h-2 rounded-full bg-green-400" />
                <span className="text-primary-100">현금 {formatCurrency(assetSummary?.by_type?.CASH || 0)}</span>
              </div>
              <div className="flex items-center gap-1.5">
                <div className="w-2 h-2 rounded-full bg-purple-400" />
                <span className="text-primary-100">주식 {formatCurrency(assetSummary?.by_type?.STOCK || 0)}</span>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Monthly Summary */}
        <div className="grid grid-cols-2 gap-3">
          <Card>
            <CardContent className="p-4">
              <div className="flex items-center gap-2 mb-2">
                <div className="w-8 h-8 rounded-lg bg-green-500/20 flex items-center justify-center">
                  <TrendingUp className="w-4 h-4 text-green-500" />
                </div>
                <span className="text-dark-400 text-sm">이번 달 수입</span>
              </div>
              <p className="text-xl font-bold text-white">
                {formatCurrency(currentMonth?.total_income || 0)}
              </p>
            </CardContent>
          </Card>
          <Card>
            <CardContent className="p-4">
              <div className="flex items-center gap-2 mb-2">
                <div className="w-8 h-8 rounded-lg bg-red-500/20 flex items-center justify-center">
                  <TrendingDown className="w-4 h-4 text-red-500" />
                </div>
                <span className="text-dark-400 text-sm">이번 달 지출</span>
              </div>
              <p className="text-xl font-bold text-white">
                {formatCurrency(currentMonth?.total_expense || 0)}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Trend Chart */}
        <Card>
          <CardHeader>
            <CardTitle>수입/지출 추이</CardTitle>
          </CardHeader>
          <CardContent>
            {monthlyTrend.length > 0 ? (
              <TrendChart data={monthlyTrend} />
            ) : (
              <div className="h-[200px] flex items-center justify-center text-dark-400">
                데이터가 없습니다
              </div>
            )}
          </CardContent>
        </Card>

        {/* Category Breakdown */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>카테고리별 지출</CardTitle>
            <Link to="/transactions" className="text-sm text-primary-500 hover:text-primary-400">
              자세히
            </Link>
          </CardHeader>
          <CardContent>
            {categoryRatio.length > 0 ? (
              <CategoryPieChart data={categoryRatio} />
            ) : (
              <div className="h-[140px] flex items-center justify-center text-dark-400">
                데이터가 없습니다
              </div>
            )}
          </CardContent>
        </Card>

        {/* Recent Transactions */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>최근 거래</CardTitle>
            <Link
              to="/transactions"
              className="flex items-center gap-1 text-sm text-primary-500 hover:text-primary-400"
            >
              전체보기 <ArrowRight className="w-4 h-4" />
            </Link>
          </CardHeader>
          <CardContent className="p-0">
            {recentTransactions.length > 0 ? (
              <div className="divide-y divide-dark-800">
                {recentTransactions.map((tx) => (
                  <div key={tx.id} className="flex items-center justify-between px-5 py-3">
                    <div className="flex items-center gap-3">
                      <div className={`
                        w-10 h-10 rounded-xl flex items-center justify-center
                        ${tx.type === 'INCOME' ? 'bg-green-500/20' : 'bg-red-500/20'}
                      `}>
                        <Receipt className={`w-5 h-5 ${tx.type === 'INCOME' ? 'text-green-500' : 'text-red-500'}`} />
                      </div>
                      <div>
                        <p className="text-white font-medium">
                          {tx.category?.name || '미분류'}
                        </p>
                        <p className="text-dark-400 text-sm">
                          {format(new Date(tx.date), 'M월 d일', { locale: ko })}
                        </p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className={`font-semibold ${tx.type === 'INCOME' ? 'text-green-500' : 'text-red-500'}`}>
                        {tx.type === 'INCOME' ? '+' : '-'}{formatCurrency(tx.amount)}
                      </p>
                      {tx.is_fixed && (
                        <Badge variant="info" size="sm">고정</Badge>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <EmptyState
                icon={Receipt}
                title="거래 내역이 없습니다"
                description="첫 거래를 추가해보세요"
              />
            )}
          </CardContent>
        </Card>
      </div>
    </PageContainer>
  );
}
