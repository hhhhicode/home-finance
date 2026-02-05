import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import { PinInput } from '../components/ui/PinInput';
import { Wallet, Copy, Check } from 'lucide-react';

export function RegisterPage() {
  const [step, setStep] = useState<'pin' | 'confirm' | 'complete'>('pin');
  const [pin, setPin] = useState('');
  const [userId, setUserId] = useState('');
  const [error, setError] = useState('');
  const [copied, setCopied] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handlePinComplete = (enteredPin: string) => {
    setPin(enteredPin);
    setStep('confirm');
    setError('');
  };

  const handleConfirmComplete = async (confirmedPin: string) => {
    if (confirmedPin !== pin) {
      setError('PIN이 일치하지 않습니다.');
      return;
    }

    setIsLoading(true);
    setError('');
    try {
      const newUserId = await register(pin);
      setUserId(newUserId);
      setStep('complete');
    } catch {
      setError('회원가입에 실패했습니다. 다시 시도해주세요.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCopy = async () => {
    await navigator.clipboard.writeText(userId);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-6 bg-gradient-to-br from-dark-950 via-dark-900 to-dark-950">
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary-600 mb-4">
            <Wallet className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-white">회원가입</h1>
          <p className="text-dark-400 mt-2">새 계정을 만드세요</p>
        </div>

        <div className="bg-dark-900/50 backdrop-blur-sm rounded-2xl p-6 border border-dark-800">
          {step === 'pin' && (
            <div className="space-y-4 text-center">
              <p className="text-dark-300">PIN을 설정하세요 (6자리)</p>
              <PinInput onComplete={handlePinComplete} />
            </div>
          )}

          {step === 'confirm' && (
            <div className="space-y-4 text-center">
              <button
                onClick={() => { setStep('pin'); setError(''); }}
                className="text-sm text-dark-400 hover:text-white transition-colors"
              >
                ← 뒤로
              </button>
              <p className="text-dark-300">PIN을 다시 입력하세요</p>
              <PinInput
                onComplete={handleConfirmComplete}
                disabled={isLoading}
                error={error}
              />
            </div>
          )}

          {step === 'complete' && (
            <div className="space-y-6 text-center">
              <div className="w-16 h-16 mx-auto rounded-full bg-green-500/20 flex items-center justify-center">
                <Check className="w-8 h-8 text-green-500" />
              </div>
              <div>
                <p className="text-white font-semibold mb-2">회원가입 완료!</p>
                <p className="text-dark-400 text-sm">
                  아래 ID를 안전하게 보관하세요. 로그인할 때 필요합니다.
                </p>
              </div>
              <div className="bg-dark-800 rounded-xl p-4">
                <p className="text-xs text-dark-400 mb-2">사용자 ID</p>
                <div className="flex items-center gap-2">
                  <code className="flex-1 text-sm text-primary-400 break-all">{userId}</code>
                  <button
                    onClick={handleCopy}
                    className="p-2 hover:bg-dark-700 rounded-lg transition-colors"
                  >
                    {copied ? (
                      <Check className="w-4 h-4 text-green-500" />
                    ) : (
                      <Copy className="w-4 h-4 text-dark-400" />
                    )}
                  </button>
                </div>
              </div>
              <button
                onClick={() => navigate('/login')}
                className="w-full py-3 bg-primary-600 hover:bg-primary-700 text-white
                  font-semibold rounded-xl transition-colors"
              >
                로그인하기
              </button>
            </div>
          )}
        </div>

        {step !== 'complete' && (
          <p className="text-center mt-6 text-dark-400">
            이미 계정이 있으신가요?{' '}
            <Link to="/login" className="text-primary-500 hover:text-primary-400">
              로그인
            </Link>
          </p>
        )}
      </div>
    </div>
  );
}
