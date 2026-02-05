import { useAuth } from '../../contexts/AuthContext';
import { Bell, User } from 'lucide-react';

interface HeaderProps {
  title: string;
}

export function Header({ title }: HeaderProps) {
  useAuth();

  return (
    <header className="sticky top-0 z-30 bg-dark-950/95 backdrop-blur-lg border-b border-dark-800 md:hidden">
      <div className="flex items-center justify-between h-14 px-4">
        <h1 className="text-lg font-bold text-white">{title}</h1>
        <div className="flex items-center gap-1">
          <button className="w-11 h-11 flex items-center justify-center hover:bg-dark-800 rounded-xl transition-colors relative">
            <Bell className="w-5 h-5 text-dark-400" />
          </button>
          <button className="w-11 h-11 flex items-center justify-center hover:bg-dark-800 rounded-xl transition-colors">
            <User className="w-5 h-5 text-dark-400" />
          </button>
        </div>
      </div>
    </header>
  );
}
