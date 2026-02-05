import { useState, useEffect } from 'react';
import { PageContainer } from '../components/layout';
import { Card, CardContent, CardHeader, CardTitle, Button, Modal, Input, Select, Badge, EmptyState } from '../components/ui';
import { budgetService } from '../services/budgets';
import { categoryService } from '../services/categories';
import { reportService } from '../services/reports';
import { Plus, PiggyBank, Loader2, Edit2, Trash2 } from 'lucide-react';
import { format } from 'date-fns';
import type { Budget, Category, BudgetVsActual } from '../types';

export function BudgetsPage() {
  const [budgets, setBudgets] = useState<Budget[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [budgetVsActual, setBudgetVsActual] = useState<BudgetVsActual[]>([]);
  const [yearMonth, setYearMonth] = useState(format(new Date(), 'yyyy-MM'));
  const [isLoading, setIsLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingBudget, setEditingBudget] = useState<Budget | null>(null);

  // Form state
  const [categoryId, setCategoryId] = useState('');
  const [amount, setAmount] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const fetchData = async () => {
    setIsLoading(true);
    try {
      const [budgetsData, categoriesData, bvaData] = await Promise.all([
        budgetService.getByMonth(yearMonth),
        categoryService.getAll('EXPENSE'),
        reportService.getBudgetVsActual(yearMonth),
      ]);
      setBudgets(budgetsData);
      setCategories(categoriesData);
      setBudgetVsActual(bvaData);
    } catch (error) {
      console.error('Failed to fetch data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [yearMonth]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!amount) return;

    setIsSubmitting(true);
    try {
      if (editingBudget) {
        await budgetService.update(editingBudget.id, { amount: parseFloat(amount) });
      } else {
        await budgetService.create({
          category_id: categoryId || undefined,
          year_month: yearMonth,
          amount: parseFloat(amount),
          currency_code: 'KRW',
        });
      }
      await fetchData();
      setIsModalOpen(false);
      setEditingBudget(null);
      setCategoryId('');
      setAmount('');
    } catch (error) {
      console.error('Failed to save budget:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm('정말 삭제하시겠습니까?')) return;
    try {
      await budgetService.delete(id);
      await fetchData();
    } catch (error) {
      console.error('Failed to delete budget:', error);
    }
  };

  const openEdit = (budget: Budget) => {
    setEditingBudget(budget);
    setCategoryId(budget.category_id || '');
    setAmount(budget.amount.toString());
    setIsModalOpen(true);
  };

  const formatCurrency = (value: number) => `₩${Math.round(Number(value) || 0).toLocaleString()}`;
  const totalBudget = budgets.reduce((sum, b) => sum + Number(b.amount), 0);
  const totalSpent = budgetVsActual
    .filter(b => b.category_id !== null)
    .reduce((sum, b) => sum + Number(b.actual), 0);

  return (
    <PageContainer
      title="예산관리"
      action={
        <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => setIsModalOpen(true)}>
          추가
        </Button>
      }
    >
      {/* Month Selector */}
      <div className="mb-4">
        <Input
          type="month"
          value={yearMonth}
          onChange={(e) => setYearMonth(e.target.value)}
          className="max-w-[180px]"
        />
      </div>

      {isLoading ? (
        <div className="flex items-center justify-center h-64">
          <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
        </div>
      ) : (
        <div className="space-y-4">
          {/* Summary Card */}
          <Card className="bg-gradient-to-br from-purple-600 to-purple-700 border-0">
            <CardContent className="p-5">
              <div className="flex justify-between items-start mb-4">
                <div>
                  <p className="text-purple-200 text-sm mb-1">이번 달 예산</p>
                  <p className="text-2xl font-bold text-white">{formatCurrency(totalBudget)}</p>
                </div>
                <div className="text-right">
                  <p className="text-purple-200 text-sm mb-1">사용금액</p>
                  <p className="text-2xl font-bold text-white">{formatCurrency(totalSpent)}</p>
                </div>
              </div>
              <div className="w-full bg-purple-800/50 rounded-full h-3">
                <div
                  className={`h-3 rounded-full transition-all ${
                    totalSpent > totalBudget ? 'bg-red-500' : 'bg-white'
                  }`}
                  style={{ width: `${Math.min((totalSpent / totalBudget) * 100 || 0, 100)}%` }}
                />
              </div>
              <p className="text-purple-200 text-sm mt-2">
                {totalBudget > 0 ? `${((totalSpent / totalBudget) * 100).toFixed(0)}% 사용` : '예산을 설정하세요'}
              </p>
            </CardContent>
          </Card>

          {/* Budget List */}
          {budgetVsActual.length === 0 ? (
            <EmptyState
              icon={PiggyBank}
              title="예산이 없습니다"
              description="카테고리별 예산을 설정해보세요"
              action={
                <Button onClick={() => setIsModalOpen(true)} leftIcon={<Plus className="w-4 h-4" />}>
                  예산 추가
                </Button>
              }
            />
          ) : (
            <Card>
              <CardHeader>
                <CardTitle>카테고리별 예산</CardTitle>
              </CardHeader>
              <div className="divide-y divide-dark-800">
                {budgetVsActual.map((item) => {
                  const budget = budgets.find(b => b.category_id === item.category_id);
                  const percentage = item.budgeted > 0 ? (item.actual / item.budgeted) * 100 : 0;

                  return (
                    <div key={item.category_id || 'total'} className="px-5 py-4">
                      <div className="flex justify-between items-center mb-2">
                        <div className="flex items-center gap-2">
                          <span className="text-white font-medium">{item.category_name}</span>
                          {item.is_over && <Badge variant="danger">초과</Badge>}
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-dark-400 text-sm">
                            {formatCurrency(item.actual)} / {formatCurrency(item.budgeted)}
                          </span>
                          {budget && (
                            <div className="flex gap-1">
                              <button
                                onClick={() => openEdit(budget)}
                                className="p-1.5 hover:bg-dark-700 rounded-lg transition-colors"
                              >
                                <Edit2 className="w-4 h-4 text-dark-400" />
                              </button>
                              <button
                                onClick={() => handleDelete(budget.id)}
                                className="p-1.5 hover:bg-dark-700 rounded-lg transition-colors"
                              >
                                <Trash2 className="w-4 h-4 text-dark-400" />
                              </button>
                            </div>
                          )}
                        </div>
                      </div>
                      <div className="w-full bg-dark-800 rounded-full h-2">
                        <div
                          className={`h-2 rounded-full transition-all ${
                            percentage > 100 ? 'bg-red-500' : percentage > 80 ? 'bg-yellow-500' : 'bg-primary-500'
                          }`}
                          style={{ width: `${Math.min(percentage, 100)}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </Card>
          )}
        </div>
      )}

      {/* Add/Edit Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => { setIsModalOpen(false); setEditingBudget(null); setCategoryId(''); setAmount(''); }}
        title={editingBudget ? '예산 수정' : '예산 추가'}
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          {!editingBudget && (
            <Select
              label="카테고리"
              value={categoryId}
              onChange={(e) => setCategoryId(e.target.value)}
              options={[
                { value: '', label: '전체 (총 예산)' },
                ...categories.map(c => ({ value: c.id, label: c.name })),
              ]}
            />
          )}
          <Input
            label="예산 금액"
            type="number"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            placeholder="0"
            min="0"
          />
          <div className="flex gap-3 pt-2">
            <Button
              type="button"
              variant="secondary"
              onClick={() => { setIsModalOpen(false); setEditingBudget(null); }}
              className="flex-1"
            >
              취소
            </Button>
            <Button type="submit" isLoading={isSubmitting} className="flex-1">
              {editingBudget ? '수정' : '추가'}
            </Button>
          </div>
        </form>
      </Modal>

      {/* Mobile FAB */}
      <button
        onClick={() => setIsModalOpen(true)}
        className="fixed right-4 bottom-20 md:hidden w-14 h-14 bg-primary-600 hover:bg-primary-700
          rounded-full shadow-lg flex items-center justify-center z-30 transition-colors"
      >
        <Plus className="w-6 h-6 text-white" />
      </button>
    </PageContainer>
  );
}
