import { NavLink } from 'react-router-dom';
import { Home, Receipt, PiggyBank, Wallet, Settings } from 'lucide-react';

const navItems = [
  { to: '/', icon: Home, label: '홈' },
  { to: '/transactions', icon: Receipt, label: '거래' },
  { to: '/budgets', icon: PiggyBank, label: '예산' },
  { to: '/assets', icon: Wallet, label: '자산' },
  { to: '/settings', icon: Settings, label: '설정' },
];

export function BottomNav() {
  return (
    <nav className="fixed bottom-0 left-0 right-0 bg-dark-900/95 backdrop-blur-lg border-t border-dark-800 pb-safe z-40 md:hidden">
      <div className="flex items-center justify-around h-16">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) => `
              flex flex-col items-center justify-center gap-0.5 min-w-[56px] min-h-[44px] px-2 py-1.5 rounded-xl
              transition-colors duration-200 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-500
              ${isActive
                ? 'text-primary-500'
                : 'text-dark-400 active:text-dark-200'}
            `}
          >
            <Icon className="w-5 h-5" />
            <span className="text-[11px] font-medium">{label}</span>
          </NavLink>
        ))}
      </div>
    </nav>
  );
}
