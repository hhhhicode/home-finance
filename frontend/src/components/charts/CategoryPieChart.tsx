import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import type { CategoryRatio } from '../../types';

interface CategoryPieChartProps {
  data: CategoryRatio[];
}

const COLORS = ['#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b', '#10b981', '#6366f1', '#14b8a6'];

export function CategoryPieChart({ data }: CategoryPieChartProps) {
  const topCategories = data.slice(0, 5);
  const otherAmount = data.slice(5).reduce((sum, cat) => sum + cat.amount, 0);

  const chartData = otherAmount > 0
    ? [...topCategories, { category_id: 'other', category_name: '기타', amount: otherAmount, percentage: 0 }]
    : topCategories;

  return (
    <div className="flex items-center gap-4">
      <ResponsiveContainer width={140} height={140}>
        <PieChart>
          <Pie
            data={chartData}
            cx="50%"
            cy="50%"
            innerRadius={40}
            outerRadius={65}
            paddingAngle={2}
            dataKey="amount"
          >
            {chartData.map((_, index) => (
              <Cell key={index} fill={COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          <Tooltip
            contentStyle={{
              backgroundColor: '#1e293b',
              border: '1px solid #334155',
              borderRadius: '12px',
            }}
            formatter={(value: number | undefined) => [`₩${(value ?? 0).toLocaleString()}`, '']}
          />
        </PieChart>
      </ResponsiveContainer>
      <div className="flex-1 space-y-2">
        {chartData.slice(0, 4).map((cat, index) => (
          <div key={cat.category_id} className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div
                className="w-3 h-3 rounded-full"
                style={{ backgroundColor: COLORS[index] }}
              />
              <span className="text-sm text-dark-300 truncate max-w-[80px]">
                {cat.category_name}
              </span>
            </div>
            <span className="text-sm font-medium text-white">
              {cat.percentage.toFixed(0)}%
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
