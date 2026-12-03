'use client';

import Link from 'next/link';
import { usePublicJobs } from '@/features/jobs/hooks/usePublicJob';
import JobGridCard from '@/components/ui/JobGridCard';
import JobSearchBar from '@/components/ui/JobSearchBar';
import CategoryBrowseSection from '@/components/ui/CategoryBrowseSection';
import { useAppliedJobIds } from '@/features/applications/hooks/useApplyJob';

export default function SeekerHomePage() {
    const { data, isLoading, isError } = usePublicJobs({ page: 1, page_size: 9 });
    const jobs = data?.results ?? [];
    const jobIds = jobs.map((j) => j.id);
    const { data: appliedIds } = useAppliedJobIds(jobIds);

    return (
        <div className="bg-[#F5F6F8]">
            {/* Hero — Deep Navy solid editorial header */}
            <section className="border-b border-slate-800 bg-[#0B2545] px-4 pb-10 pt-10 sm:px-6 sm:pt-12">
                <div className="mx-auto max-w-6xl">
                    <div className="max-w-2xl">
                        <h1 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">
                            Tìm việc làm từ doanh nghiệp đã xác thực
                        </h1>
                        <p className="mt-2 text-sm leading-relaxed text-slate-300">
                            Tra cứu vị trí tuyển dụng minh bạch mức lương, lọc theo tỉnh thành và nộp hồ sơ trực tiếp.
                        </p>
                    </div>

                    <div className="mt-6">
                        <JobSearchBar variant="hero" />
                    </div>

                    <div className="mt-5">
                        <CategoryBrowseSection />
                    </div>
                </div>
            </section>

            {/* Danh sách việc làm */}
            <section className="mx-auto max-w-6xl px-4 py-9 sm:px-6">
                <div className="mb-5 flex items-end justify-between border-b border-slate-200 pb-3">
                    <div>
                        <h2 className="text-lg font-bold text-slate-900">Việc làm mới đăng</h2>
                        <p className="mt-0.5 text-xs text-slate-500">
                            Cập nhật từ các doanh nghiệp đã qua kiểm duyệt giấy phép kinh doanh
                        </p>
                    </div>
                    <Link
                        href="/jobs"
                        className="text-sm font-medium text-[#0F766E] hover:text-[#115E59] hover:underline"
                    >
                        Xem tất cả ({data?.count ?? jobs.length})
                    </Link>
                </div>

                {isLoading ? (
                    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                        {Array.from({ length: 6 }).map((_, idx) => (
                            <div
                                key={idx}
                                className="h-36 animate-pulse rounded-lg border border-slate-200 bg-white p-4"
                            />
                        ))}
                    </div>
                ) : isError ? (
                    <div className="rounded-lg border border-red-200 bg-red-50 py-12 text-center text-sm text-red-700">
                        Không thể tải danh sách việc làm. Vui lòng thử tải lại trang.
                    </div>
                ) : jobs.length === 0 ? (
                    <div className="rounded-lg border border-dashed border-slate-300 bg-white py-12 text-center text-sm text-slate-500">
                        Chưa có tin tuyển dụng nào đang mở.
                    </div>
                ) : (
                    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                        {jobs.map((job) => (
                            <JobGridCard key={job.id} job={job} isApplied={appliedIds?.has(job.id)} />
                        ))}
                    </div>
                )}
            </section>
        </div>
    );
}
