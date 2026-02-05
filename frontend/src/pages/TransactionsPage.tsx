import { useState } from 'react';
import { PageContainer } from '../components/layout';
import { Card, CardContent, Button, Modal, Badge, Select, EmptyState } from '../components/ui';
import { TransactionForm } from '../components/forms/TransactionForm';
import { useTransactions } from '../hooks/useTransactions';
import { Plus, Receipt, Filter, Trash2, Edit2, Loader2, ChevronLeft, ChevronRight } from 'lucide-react';
import { format } from 'date-fns';
import { ko } from 'date-fns/locale';
import type { Transaction, TransactionType, TransactionCreate } from '../types';

export function TransactionsPage() {
  const {
    transactions,
    categories,
    total,
    filters,
    setFilters,
    page,
    setPage,
    isLoading,
    createTransaction,
    updateTransaction,
    deleteTransaction,
  } = useTransactions();

  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingTransaction, setEditingTransaction] = useState<Transaction | null>(null);
  const [showFilters, setShowFilters] = useState(false);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  const handleCreate = async (data: TransactionCreate) => {
    await createTransaction(data);
    setIsModalOpen(false);
  };

  const handleUpdate = async (data: TransactionCreate) => {
    if (editingTransaction) {
      await updateTransaction(editingTransaction.id, data);
      setEditingTransaction(null);
    }
  };

  const handleDelete = async (id: string) => {
    if (confirm('정말 삭제하시겠습니까?')) {
      setDeletingId(id);
      await deleteTransaction(id);
      setDeletingId(null);
    }
  };

  const formatCurrency = (value: number) => `₩${value.toLocaleString()}`;
  const totalPages = Math.ceil(total / 20);

  return (
    <PageContainer
      title="거래내역"
      action={
        <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => setIsModalOpen(true)}>
          추가
        </Button>
      }
    >
      {/* Mobile Add Button */}
      <button
        onClick={() => setIsModalOpen(true)}
        className="fixed right-4 bottom-20 md:hidden w-14 h-14 bg-primary-600 hover:bg-primary-700
          rounded-full shadow-lg flex items-center justify-center z-30 transition-colors"
      >
        <Plus className="w-6 h-6 text-white" />
      </button>

      {/* Filters */}
      <div className="flex items-center gap-2 mb-4">
        <Button
          variant={showFilters ? 'primary' : 'secondary'}
          size="sm"
          leftIcon={<Filter className="w-4 h-4" />}
          onClick={() => setShowFilters(!showFilters)}
        >
          필터
        </Button>
        {filters.type && (
          <Badge variant={filters.type === 'INCOME' ? 'success' : 'danger'}>
            {filters.type === 'INCOME' ? '수입' : '지출'}
          </Badge>
        )}
      </div>

      {showFilters && (
        <Card className="mb-4">
          <CardContent className="p-4">
            <div className="grid grid-cols-2 gap-3">
              <Select
                label="유형"
                value={filters.type || ''}
                onChange={(e) => setFilters({ ...filters, type: e.target.value as TransactionType || undefined })}
                options={[
                  { value: '', label: '전체' },
                  { value: 'INCOME', label: '수입' },
                  { value: 'EXPENSE', label: '지출' },
                ]}
              />
              <Select
                label="카테고리"
                value={filters.category_id || ''}
                onChange={(e) => setFilters({ ...filters, category_id: e.target.value || undefined })}
                options={[
                  { value: '', label: '전체' },
                  ...categories.map(c => ({ value: c.id, label: c.name })),
                ]}
              />
            </div>
          </CardContent>
        </Card>
      )}

      {/* Transaction List */}
      {isLoading ? (
        <div className="flex items-center justify-center h-64">
          <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
        </div>
      ) : transactions.length === 0 ? (
        <EmptyState
          icon={Receipt}
          title="거래 내역이 없습니다"
          description="새 거래를 추가해보세요"
          action={
            <Button onClick={() => setIsModalOpen(true)} leftIcon={<Plus className="w-4 h-4" />}>
              거래 추가
            </Button>
          }
        />
      ) : (
        <>
          <Card>
            <div className="divide-y divide-dark-800">
              {transactions.map((tx) => (
                <div key={tx.id} className="flex items-center justify-between px-4 py-3.5 hover:bg-dark-800/50 transition-colors">
                  <div className="flex items-center gap-3 flex-1 min-w-0">
                    <div className={`
                      w-10 h-10 rounded-xl flex items-center justify-center shrink-0
                      ${tx.type === 'INCOME' ? 'bg-green-500/20' : 'bg-red-500/20'}
                    `}>
                      <Receipt className={`w-5 h-5 ${tx.type === 'INCOME' ? 'text-green-500' : 'text-red-500'}`} />
                    </div>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <p className="text-white font-medium truncate">{tx.category?.name || '미분류'}</p>
                        {tx.is_fixed && <Badge variant="info" size="sm">고정</Badge>}
                      </div>
                      <p className="text-dark-400 text-sm">
                        {format(new Date(tx.date), 'yyyy.MM.dd', { locale: ko })}
                        {tx.memo && ` · ${tx.memo}`}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <p className={`font-semibold whitespace-nowrap ${tx.type === 'INCOME' ? 'text-green-500' : 'text-red-500'}`}>
                      {tx.type === 'INCOME' ? '+' : '-'}{formatCurrency(tx.amount)}
                    </p>
                    <div className="flex gap-1">
                      <button
                        onClick={() => setEditingTransaction(tx)}
                        className="w-10 h-10 flex items-center justify-center hover:bg-dark-700 rounded-xl transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-500"
                        aria-label="수정"
                      >
                        <Edit2 className="w-4 h-4 text-dark-400" />
                      </button>
                      <button
                        onClick={() => handleDelete(tx.id)}
                        disabled={deletingId === tx.id}
                        className="w-10 h-10 flex items-center justify-center hover:bg-dark-700 rounded-xl transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-500 disabled:opacity-50"
                        aria-label="삭제"
                      >
                        {deletingId === tx.id ? (
                          <Loader2 className="w-4 h-4 animate-spin text-dark-400" />
                        ) : (
                          <Trash2 className="w-4 h-4 text-dark-400" />
                        )}
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </Card>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-center gap-2 mt-4">
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setPage(p => Math.max(0, p - 1))}
                disabled={page === 0}
              >
                <ChevronLeft className="w-4 h-4" />
              </Button>
              <span className="text-dark-400 text-sm">
                {page + 1} / {totalPages}
              </span>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setPage(p => Math.min(totalPages - 1, p + 1))}
                disabled={page >= totalPages - 1}
              >
                <ChevronRight className="w-4 h-4" />
              </Button>
            </div>
          )}
        </>
      )}

      {/* Create Modal */}
      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} title="거래 추가">
        <TransactionForm
          categories={categories}
          onSubmit={handleCreate}
          onCancel={() => setIsModalOpen(false)}
        />
      </Modal>

      {/* Edit Modal */}
      <Modal
        isOpen={!!editingTransaction}
        onClose={() => setEditingTransaction(null)}
        title="거래 수정"
      >
        {editingTransaction && (
          <TransactionForm
            categories={categories}
            initialData={editingTransaction}
            onSubmit={handleUpdate}
            onCancel={() => setEditingTransaction(null)}
          />
        )}
      </Modal>
    </PageContainer>
  );
}
