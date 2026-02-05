import { type ReactNode } from 'react';
import { Header } from './Header';

interface PageContainerProps {
  title: string;
  children: ReactNode;
  action?: ReactNode;
}

export function PageContainer({ title, children, action }: PageContainerProps) {
  return (
    <>
      <Header title={title} />
      <div className="hidden md:flex items-center justify-between h-16 px-6 border-b border-dark-800">
        <h1 className="text-xl font-bold text-white">{title}</h1>
        {action}
      </div>
      <div className="p-4 md:p-6">
        {children}
      </div>
    </>
  );
}
