import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { PinInput } from '../components/ui/PinInput';
import { Wallet } from 'lucide-react';

export function LoginPage() {
  const [userId, setUserId] = useState('');
  const [step, setStep] = useState<'id' | 'pin'>('id');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleIdSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (userId.trim()) {
      setStep('pin');
      setError('');
    }
  };

  const handlePinComplete = async (pin: string) => {
    setIsLoading(true);
    setError('');
    try {
      await login(userId, pin);
      navigate('/');
    } catch {
      setError('잘못된 PIN입니다. 다시 시도해주세요.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-6 bg-gradient-to-br from-dark-950 via-dark-900 to-dark-950">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary-600 mb-4">
            <Wallet className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-white">홈 파이낸스</h1>
          <p className="text-dark-400 mt-2">가계부 관리의 시작</p>
        </div>

        <div className="bg-dark-900/50 backdrop-blur-sm rounded-2xl p-6 border border-dark-800">
          {step === 'id' ? (
            <form onSubmit={handleIdSubmit} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-dark-300 mb-2">
                  사용자 ID
                </label>
                <input
                  type="text"
                  value={userId}
                  onChange={(e) => setUserId(e.target.value)}
                  placeholder="사용자 ID를 입력하세요"
                  className="w-full px-4 py-3 bg-dark-800 border border-dark-700 rounded-xl
                    text-white placeholder-dark-500 focus:outline-none focus:ring-2
                    focus:ring-primary-500 focus:border-transparent transition-all"
                />
              </div>
              <button
                type="submit"
                className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white
                  font-semibold rounded-xl transition-colors"
              >
                다음
              </button>
            </form>
          ) : (
            <div className="space-y-4">
              <button
                onClick={() => setStep('id')}
                className="text-sm text-dark-400 hover:text-white transition-colors"
              >
                ← 뒤로
              </button>
              <div className="text-center">
                <p className="text-dark-300 mb-4">PIN을 입력하세요</p>
                <PinInput
                  onComplete={handlePinComplete}
                  disabled={isLoading}
                  error={error}
                />
              </div>
            </div>
          )}
        </div>

        <p className="text-center mt-6 text-dark-400">
          계정이 없으신가요?{' '}
          <Link to="/register" className="text-primary-500 hover:text-primary-400">
            회원가입
          </Link>
        </p>
      </div>
    </div>
  );
}
