import PendingReviewWidget from "@/features/accounts/components/PendingReviewWidget";
import JobConversionFunnelWidget from "@/features/companines/components/JobConversionFunnelWidget";
import SystemOverviewWidget from "@/features/companines/components/SystemOverviewWidget";

export default function AdminDashboardPage() {
    return (
        <div className="flex flex-col gap-6 pb-8">
            <div className="border-b border-slate-200 pb-4">
                <h1 className="text-xl font-bold text-slate-900">Bảng điều khiển quản trị</h1>
                <p className="mt-1 text-sm text-slate-500">
                    Giám sát hàng đợi kiểm duyệt nội dung, chứng nhận doanh nghiệp và chỉ số vận hành toàn sàn.
                </p>
            </div>

            <section className="flex flex-col gap-3">
                <h2 className="text-sm font-semibold text-slate-700">Hàng đợi cần xử lý</h2>
                <PendingReviewWidget />
            </section>

            <section className="flex flex-col gap-3">
                <h2 className="text-sm font-semibold text-slate-700">Chỉ số toàn hệ thống</h2>
                <SystemOverviewWidget />
            </section>

            <section className="grid grid-cols-1 gap-5 lg:grid-cols-2">
                <JobConversionFunnelWidget />
            </section>
        </div>
    );
}
