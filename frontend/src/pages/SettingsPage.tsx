import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { PageContainer } from '../components/layout';
import { Card, CardContent, Button, Modal, Input } from '../components/ui';
import { useAuth } from '../contexts/AuthContext';
import { LogOut, Key, User, Info, ChevronRight } from 'lucide-react';

export function SettingsPage() {
  const { user, logout, changePin } = useAuth();
  const navigate = useNavigate();
  const [isPinModalOpen, setIsPinModalOpen] = useState(false);
  const [currentPin, setCurrentPin] = useState('');
  const [newPin, setNewPin] = useState('');
  const [confirmPin, setConfirmPin] = useState('');
  const [pinError, setPinError] = useState('');
  const [isChangingPin, setIsChangingPin] = useState(false);

  const handleLogout = () => {
    if (confirm('로그아웃 하시겠습니까?')) {
      logout();
      navigate('/login');
    }
  };

  const handlePinChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setPinError('');

    if (newPin.length < 4) {
      setPinError('PIN은 최소 4자리 이상이어야 합니다.');
      return;
    }
    if (newPin !== confirmPin) {
      setPinError('새 PIN이 일치하지 않습니다.');
      return;
    }

    setIsChangingPin(true);
    try {
      await changePin(currentPin, newPin);
      setIsPinModalOpen(false);
      setCurrentPin('');
      setNewPin('');
      setConfirmPin('');
      alert('PIN이 변경되었습니다.');
    } catch {
      setPinError('현재 PIN이 올바르지 않습니다.');
    } finally {
      setIsChangingPin(false);
    }
  };

  return (
    <PageContainer title="설정">
      <div className="space-y-4">
        {/* User Info */}
        <Card>
          <CardContent className="p-5">
            <div className="flex items-center gap-4">
              <div className="w-14 h-14 rounded-2xl bg-primary-600/20 flex items-center justify-center">
                <User className="w-7 h-7 text-primary-500" />
              </div>
              <div>
                <p className="text-white font-semibold">사용자</p>
                <p className="text-dark-400 text-sm truncate max-w-[200px]">
                  ID: {user?.id.slice(0, 8)}...
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Settings List */}
        <Card>
          <div className="divide-y divide-dark-800">
            <button
              onClick={() => setIsPinModalOpen(true)}
              className="w-full flex items-center justify-between px-5 py-4 hover:bg-dark-800/50 transition-colors"
            >
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-purple-500/20 flex items-center justify-center">
                  <Key className="w-5 h-5 text-purple-400" />
                </div>
                <span className="text-white">PIN 변경</span>
              </div>
              <ChevronRight className="w-5 h-5 text-dark-400" />
            </button>
            <button
              onClick={handleLogout}
              className="w-full flex items-center justify-between px-5 py-4 hover:bg-dark-800/50 transition-colors"
            >
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-red-500/20 flex items-center justify-center">
                  <LogOut className="w-5 h-5 text-red-400" />
                </div>
                <span className="text-red-400">로그아웃</span>
              </div>
              <ChevronRight className="w-5 h-5 text-dark-400" />
            </button>
          </div>
        </Card>

        {/* App Info */}
        <Card>
          <CardContent className="p-5">
            <div className="flex items-center gap-3 mb-4">
              <Info className="w-5 h-5 text-dark-400" />
              <span className="text-dark-300 font-medium">앱 정보</span>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-dark-400">버전</span>
                <span className="text-white">1.0.0</span>
              </div>
              <div className="flex justify-between">
                <span className="text-dark-400">기본 통화</span>
                <span className="text-white">{user?.default_currency || 'KRW'}</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* PIN Change Modal */}
      <Modal
        isOpen={isPinModalOpen}
        onClose={() => { setIsPinModalOpen(false); setPinError(''); }}
        title="PIN 변경"
      >
        <form onSubmit={handlePinChange} className="space-y-4">
          <Input
            label="현재 PIN"
            type="password"
            value={currentPin}
            onChange={(e) => setCurrentPin(e.target.value)}
            placeholder="현재 PIN 입력"
          />
          <Input
            label="새 PIN"
            type="password"
            value={newPin}
            onChange={(e) => setNewPin(e.target.value)}
            placeholder="새 PIN 입력 (4자리 이상)"
          />
          <Input
            label="새 PIN 확인"
            type="password"
            value={confirmPin}
            onChange={(e) => setConfirmPin(e.target.value)}
            placeholder="새 PIN 다시 입력"
            error={pinError}
          />
          <div className="flex gap-3 pt-2">
            <Button
              type="button"
              variant="secondary"
              onClick={() => setIsPinModalOpen(false)}
              className="flex-1"
            >
              취소
            </Button>
            <Button type="submit" isLoading={isChangingPin} className="flex-1">
              변경
            </Button>
          </div>
        </form>
      </Modal>
    </PageContainer>
  );
}
