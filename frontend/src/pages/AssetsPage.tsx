import { useState, useEffect } from 'react';
import { PageContainer } from '../components/layout';
import { Card, CardContent, CardHeader, CardTitle, Button, Modal, Input, Select, Badge, EmptyState } from '../components/ui';
import { assetService } from '../services/assets';
import { Plus, Wallet, Loader2, Edit2, Trash2, TrendingUp } from 'lucide-react';
import type { Asset, AssetCreate, AssetType, AssetSummary } from '../types';

const assetTypeLabels: Record<AssetType, string> = {
  CASH: '현금',
  STOCK: '주식',
  OTHER: '기타',
};

const assetTypeColors: Record<AssetType, string> = {
  CASH: 'bg-green-500/20 text-green-400',
  STOCK: 'bg-purple-500/20 text-purple-400',
  OTHER: 'bg-blue-500/20 text-blue-400',
};

export function AssetsPage() {
  const [assets, setAssets] = useState<Asset[]>([]);
  const [summary, setSummary] = useState<AssetSummary | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingAsset, setEditingAsset] = useState<Asset | null>(null);

  // Form state
  const [name, setName] = useState('');
  const [type, setType] = useState<AssetType>('CASH');
  const [currentValue, setCurrentValue] = useState('');
  const [annualRate, setAnnualRate] = useState('');
  const [memo, setMemo] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  const fetchData = async () => {
    setIsLoading(true);
    try {
      const [assetsData, summaryData] = await Promise.all([
        assetService.getAll(),
        assetService.getSummary(),
      ]);
      setAssets(assetsData);
      setSummary(summaryData);
    } catch (error) {
      console.error('Failed to fetch data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const resetForm = () => {
    setName('');
    setType('CASH');
    setCurrentValue('');
    setAnnualRate('');
    setMemo('');
    setEditingAsset(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !currentValue) return;

    setIsSubmitting(true);
    try {
      const data: AssetCreate = {
        name,
        type,
        current_value: parseFloat(currentValue),
        currency_code: 'KRW',
        annual_rate: annualRate ? parseFloat(annualRate) : 0,
        memo: memo || undefined,
      };

      if (editingAsset) {
        await assetService.update(editingAsset.id, data);
      } else {
        await assetService.create(data);
      }
      await fetchData();
      setIsModalOpen(false);
      resetForm();
    } catch (error) {
      console.error('Failed to save asset:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm('정말 삭제하시겠습니까?')) return;
    try {
      await assetService.delete(id);
      await fetchData();
    } catch (error) {
      console.error('Failed to delete asset:', error);
    }
  };

  const openEdit = (asset: Asset) => {
    setEditingAsset(asset);
    setName(asset.name);
    setType(asset.type);
    setCurrentValue(asset.current_value.toString());
    setAnnualRate(asset.annual_rate.toString());
    setMemo(asset.memo || '');
    setIsModalOpen(true);
  };

  const formatCurrency = (value: number) => `₩${value.toLocaleString()}`;

  return (
    <PageContainer
      title="자산관리"
      action={
        <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => setIsModalOpen(true)}>
          추가
        </Button>
      }
    >
      {isLoading ? (
        <div className="flex items-center justify-center h-64">
          <Loader2 className="w-8 h-8 animate-spin text-primary-500" />
        </div>
      ) : (
        <div className="space-y-4">
          {/* Summary Card */}
          <Card className="bg-gradient-to-br from-primary-600 to-primary-700 border-0">
            <CardContent className="p-5">
              <div className="flex items-center justify-between mb-4">
                <span className="text-primary-100 text-sm font-medium">총 자산</span>
                <Wallet className="w-5 h-5 text-primary-200" />
              </div>
              <p className="text-3xl font-bold text-white mb-4">
                {formatCurrency(summary?.total_value || 0)}
              </p>
              <div className="grid grid-cols-3 gap-4">
                {(['CASH', 'STOCK', 'OTHER'] as AssetType[]).map((assetType) => (
                  <div key={assetType}>
                    <p className="text-primary-200 text-xs mb-1">{assetTypeLabels[assetType]}</p>
                    <p className="text-white font-semibold">
                      {formatCurrency(summary?.by_type?.[assetType] || 0)}
                    </p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Asset List */}
          {assets.length === 0 ? (
            <EmptyState
              icon={Wallet}
              title="자산이 없습니다"
              description="자산을 등록해보세요"
              action={
                <Button onClick={() => setIsModalOpen(true)} leftIcon={<Plus className="w-4 h-4" />}>
                  자산 추가
                </Button>
              }
            />
          ) : (
            <Card>
              <CardHeader>
                <CardTitle>자산 목록</CardTitle>
              </CardHeader>
              <div className="divide-y divide-dark-800">
                {assets.map((asset) => (
                  <div key={asset.id} className="flex items-center justify-between px-5 py-4">
                    <div className="flex items-center gap-3">
                      <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${assetTypeColors[asset.type]}`}>
                        {asset.type === 'STOCK' ? (
                          <TrendingUp className="w-5 h-5" />
                        ) : (
                          <Wallet className="w-5 h-5" />
                        )}
                      </div>
                      <div>
                        <div className="flex items-center gap-2">
                          <p className="text-white font-medium">{asset.name}</p>
                          <Badge variant="default" size="sm">{assetTypeLabels[asset.type]}</Badge>
                        </div>
                        {asset.annual_rate > 0 && (
                          <p className="text-dark-400 text-sm">연 수익률 {asset.annual_rate}%</p>
                        )}
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      <p className="text-white font-semibold">{formatCurrency(asset.current_value)}</p>
                      <div className="flex gap-1">
                        <button
                          onClick={() => openEdit(asset)}
                          className="p-1.5 hover:bg-dark-700 rounded-lg transition-colors"
                        >
                          <Edit2 className="w-4 h-4 text-dark-400" />
                        </button>
                        <button
                          onClick={() => handleDelete(asset.id)}
                          className="p-1.5 hover:bg-dark-700 rounded-lg transition-colors"
                        >
                          <Trash2 className="w-4 h-4 text-dark-400" />
                        </button>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          )}
        </div>
      )}

      {/* Add/Edit Modal */}
      <Modal
        isOpen={isModalOpen}
        onClose={() => { setIsModalOpen(false); resetForm(); }}
        title={editingAsset ? '자산 수정' : '자산 추가'}
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <Input
            label="자산명"
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="예: 신한은행 예금"
          />
          <Select
            label="유형"
            value={type}
            onChange={(e) => setType(e.target.value as AssetType)}
            options={[
              { value: 'CASH', label: '현금' },
              { value: 'STOCK', label: '주식' },
              { value: 'OTHER', label: '기타' },
            ]}
          />
          <Input
            label="현재 가치"
            type="number"
            value={currentValue}
            onChange={(e) => setCurrentValue(e.target.value)}
            placeholder="0"
            min="0"
          />
          <Input
            label="연 수익률 (%)"
            type="number"
            value={annualRate}
            onChange={(e) => setAnnualRate(e.target.value)}
            placeholder="0"
            step="0.1"
          />
          <Input
            label="메모 (선택)"
            value={memo}
            onChange={(e) => setMemo(e.target.value)}
            placeholder="메모"
          />
          <div className="flex gap-3 pt-2">
            <Button
              type="button"
              variant="secondary"
              onClick={() => { setIsModalOpen(false); resetForm(); }}
              className="flex-1"
            >
              취소
            </Button>
            <Button type="submit" isLoading={isSubmitting} className="flex-1">
              {editingAsset ? '수정' : '추가'}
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
