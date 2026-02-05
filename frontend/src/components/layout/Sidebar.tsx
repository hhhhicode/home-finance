import { NavLink } from 'react-router-dom';
import { Home, Receipt, PiggyBank, Wallet, Settings, Wallet2 } from 'lucide-react';

const navItems = [
  { to: '/', icon: Home, label: '대시보드' },
  { to: '/transactions', icon: Receipt, label: '거래내역' },
  { to: '/budgets', icon: PiggyBank, label: '예산관리' },
  { to: '/assets', icon: Wallet, label: '자산관리' },
  { to: '/settings', icon: Settings, label: '설정' },
];

export function Sidebar() {
  return (
    <aside className="hidden md:flex flex-col w-64 h-screen bg-dark-900 border-r border-dark-800 fixed left-0 top-0">
      <div className="flex items-center gap-3 px-6 h-16 border-b border-dark-800">
        <div className="w-10 h-10 rounded-xl bg-primary-600 flex items-center justify-center">
          <Wallet2 className="w-5 h-5 text-white" />
        </div>
        <span className="text-lg font-bold text-white">홈 파이낸스</span>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            end={to === '/'}
            className={({ isActive }) => `
              flex items-center gap-3 px-4 py-3 rounded-xl
              transition-all duration-200 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-500
              ${isActive
                ? 'bg-primary-600/10 text-primary-500'
                : 'text-dark-400 hover:text-white hover:bg-dark-800'}
            `}
          >
            <Icon className="w-5 h-5" />
            <span className="font-medium">{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="p-4 border-t border-dark-800">
        <div className="p-4 rounded-xl bg-dark-800/50 text-center">
          <p className="text-xs text-dark-400">v1.0.0</p>
        </div>
      </div>
    </aside>
  );
}
