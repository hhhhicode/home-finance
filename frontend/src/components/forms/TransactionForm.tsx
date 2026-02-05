import { useState, useEffect } from 'react';
import { Button, Input, Select } from '../ui';
import type { Transaction, TransactionCreate, TransactionType, Category } from '../../types';
import { format } from 'date-fns';

interface TransactionFormProps {
  categories: Category[];
  initialData?: Transaction;
  onSubmit: (data: TransactionCreate) => Promise<void>;
  onCancel: () => void;
}

export function TransactionForm({ categories, initialData, onSubmit, onCancel }: TransactionFormProps) {
  const [type, setType] = useState<TransactionType>(initialData?.type || 'EXPENSE');
  const [categoryId, setCategoryId] = useState(initialData?.category_id || '');
  const [amount, setAmount] = useState(initialData?.amount.toString() || '');
  const [date, setDate] = useState(initialData?.date || format(new Date(), 'yyyy-MM-dd'));
  const [memo, setMemo] = useState(initialData?.memo || '');
  const [isFixed, setIsFixed] = useState(initialData?.is_fixed || false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState('');

  const filteredCategories = categories.filter(c => c.type === type);

  useEffect(() => {
    if (!filteredCategories.find(c => c.id === categoryId)) {
      setCategoryId(filteredCategories[0]?.id || '');
    }
  }, [type, filteredCategories, categoryId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!categoryId || !amount || !date) {
      setError('필수 항목을 모두 입력해주세요.');
      return;
    }

    setIsLoading(true);
    setError('');
    try {
      await onSubmit({
        type,
        category_id: categoryId,
        amount: parseFloat(amount),
        currency_code: 'KRW',
        date,
        memo: memo || undefined,
        is_fixed: isFixed,
      });
    } catch {
      setError('저장에 실패했습니다.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      {/* Type Toggle */}
      <div className="flex rounded-xl bg-dark-800 p-1">
        <button
          type="button"
          onClick={() => setType('EXPENSE')}
          className={`flex-1 py-2.5 rounded-lg text-sm font-medium transition-all
            ${type === 'EXPENSE' ? 'bg-red-500/20 text-red-400' : 'text-dark-400'}`}
        >
          지출
        </button>
        <button
          type="button"
          onClick={() => setType('INCOME')}
          className={`flex-1 py-2.5 rounded-lg text-sm font-medium transition-all
            ${type === 'INCOME' ? 'bg-green-500/20 text-green-400' : 'text-dark-400'}`}
        >
          수입
        </button>
      </div>

      <Select
        label="카테고리"
        value={categoryId}
        onChange={(e) => setCategoryId(e.target.value)}
        options={filteredCategories.map(c => ({ value: c.id, label: c.name }))}
        placeholder="카테고리 선택"
      />

      <Input
        label="금액"
        type="number"
        value={amount}
        onChange={(e) => setAmount(e.target.value)}
        placeholder="0"
        min="0"
        step="1"
      />

      <Input
        label="날짜"
        type="date"
        value={date}
        onChange={(e) => setDate(e.target.value)}
      />

      <Input
        label="메모 (선택)"
        value={memo}
        onChange={(e) => setMemo(e.target.value)}
        placeholder="메모를 입력하세요"
      />

      <label className="flex items-center gap-3 cursor-pointer">
        <input
          type="checkbox"
          checked={isFixed}
          onChange={(e) => setIsFixed(e.target.checked)}
          className="w-5 h-5 rounded bg-dark-800 border-dark-700 text-primary-500
            focus:ring-primary-500 focus:ring-offset-0"
        />
        <span className="text-dark-300">고정 거래 (매월 반복)</span>
      </label>

      {error && <p className="text-red-500 text-sm">{error}</p>}

      <div className="flex gap-3 pt-2">
        <Button type="button" variant="secondary" onClick={onCancel} className="flex-1">
          취소
        </Button>
        <Button type="submit" isLoading={isLoading} className="flex-1">
          {initialData ? '수정' : '추가'}
        </Button>
      </div>
    </form>
  );
}
