'use client';

import { Briefcase, Users, Eye, TrendingUp } from 'lucide-react';
import { useCompanyDashboardSummary } from '@/features/companines/hooks/useCompanies';
import JobsPendingReviewWidget from '@/features/companines/components/JobsPendingReviewWidget';
import ExpiringJobsWidget from '@/features/jobs/components/ExpiringJobsWidget';
import ApplicationStatusBreakdownWidget from '@/features/companines/components/ApplicationStatusBreakdownWidget';

export default function DashboardPage() {
    const { data, isLoading } = useCompanyDashboardSummary();

    const avgAppsPerJob =
        data && data.active_job_count > 0
            ? (data.total_applications / data.active_job_count).toFixed(1)
            : '0.0';

    const stats = [
        {
            label: 'Tin đang mở',
            value: data?.active_job_count ?? '—',
            sub: 'Đang hiển thị công khai',
            icon: Briefcase,
        },
        {
            label: 'Hồ sơ ứng tuyển',
            value: data?.total_applications ?? '—',
            sub: 'Tổng đơn đã tiếp nhận',
            icon: Users,
        },
        {
            label: 'Lượt xem tin',
            value: data?.total_views?.toLocaleString('vi-VN') ?? '—',
            sub: 'Lượt xem từ ứng viên',
            icon: Eye,
        },
        {
            label: 'TB hồ sơ / tin',
            value: isLoading ? '...' : avgAppsPerJob,
            sub: 'Hiệu quả thu hút ứng viên',
            icon: TrendingUp,
        },
    ];

    return (
        <div className="space-y-6">
            <div className="border-b border-slate-200 pb-4">
                <h1 className="text-xl font-bold text-slate-900">Tổng quan tuyển dụng</h1>
                <p className="mt-1 text-sm text-slate-500">
                    Theo dõi hiệu quả tin đăng và tiến độ xử lý hồ sơ ứng viên của doanh nghiệp.
                </p>
            </div>

            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                {stats.map((s) => (
                    <div
                        key={s.label}
                        className="rounded-lg border border-slate-200 bg-white p-4"
                    >
                        <div className="flex items-center justify-between">
                            <p className="text-xs font-medium text-slate-500">{s.label}</p>
                            <s.icon className="h-4 w-4 text-slate-400" />
                        </div>
                        <p className="mt-2.5 text-2xl font-bold tabular-nums text-slate-900">
                            {isLoading ? '...' : s.value}
                        </p>
                        <p className="mt-1 text-xs text-slate-400">{s.sub}</p>
                    </div>
                ))}
            </div>

            <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
                <JobsPendingReviewWidget />
                <ExpiringJobsWidget />
            </div>

            <div>
                <ApplicationStatusBreakdownWidget />
            </div>
        </div>
    );
}
