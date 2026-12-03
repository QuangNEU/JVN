'use client';

import { useState, useMemo } from 'react';
import Link from 'next/link';
import { ChevronRight, ChevronLeft, LayoutGrid, Search, ShieldCheck, FileCheck2, BellRing } from 'lucide-react';
import { useGetApprovedCategories } from '@/features/jobs/hooks/useCategory';
import { Category } from '@/features/jobs/types/jobs';

const ITEMS_PER_PAGE = 6;

export default function CategoryBrowseSection() {
    const { data: categories, isLoading } = useGetApprovedCategories();
    const hasCategories = categories && categories.length > 0;
    const [hovered, setHovered] = useState<Category | null>(null);
    const [page, setPage] = useState(1);

    const totalPages = useMemo(
        () => Math.max(1, Math.ceil((categories?.length ?? 0) / ITEMS_PER_PAGE)),
        [categories]
    );

    const visibleCategories = useMemo(() => {
        if (!categories) return [];
        const start = (page - 1) * ITEMS_PER_PAGE;
        return categories.slice(start, start + ITEMS_PER_PAGE);
    }, [categories, page]);

    const goToPage = (next: number) => {
        setPage(next);
        setHovered(null);
    };

    return (
        <div
            className="grid min-h-[296px] grid-cols-1 overflow-hidden rounded-lg border border-slate-700/60 bg-white shadow-sm sm:grid-cols-[1fr_1.35fr]"
            onMouseLeave={() => setHovered(null)}
        >
            {/* Danh sách danh mục */}
            <div className="flex flex-col border-b border-slate-200 sm:border-b-0 sm:border-r">
                {isLoading ? (
                    <div className="flex flex-1 items-center justify-center py-10">
                        <p className="text-sm text-slate-400">Đang tải danh mục...</p>
                    </div>
                ) : hasCategories ? (
                    <>
                        <div className="flex-1 divide-y divide-slate-100">
                            {visibleCategories.map((cat: Category) => (
                                <Link
                                    key={cat.id}
                                    href={`/jobs?category_ids=${cat.id}`}
                                    onMouseEnter={() => setHovered(cat)}
                                    className={`flex items-center gap-3 px-4 py-3 text-sm font-medium transition-colors ${hovered?.id === cat.id
                                            ? 'bg-teal-50/70 text-[#0F766E]'
                                            : 'text-slate-700 hover:bg-slate-50 hover:text-[#0B2545]'
                                        }`}
                                >
                                    <span
                                        className={`flex h-7 w-7 shrink-0 items-center justify-center rounded ${hovered?.id === cat.id
                                                ? 'bg-teal-100 text-[#0F766E]'
                                                : 'bg-slate-100 text-slate-500'
                                            }`}
                                    >
                                        <LayoutGrid className="h-3.5 w-3.5" />
                                    </span>
                                    <span className="flex-1 truncate">{cat.title}</span>
                                    <ChevronRight className="h-4 w-4 shrink-0 text-slate-300" />
                                </Link>
                            ))}
                        </div>

                        {totalPages > 1 && (
                            <div className="flex items-center justify-between border-t border-slate-100 px-4 py-2.5">
                                <span className="text-xs font-medium tabular-nums text-slate-400">
                                    Trang {page}/{totalPages}
                                </span>
                                <div className="flex items-center gap-1.5">
                                    <button
                                        type="button"
                                        onClick={() => goToPage(Math.max(1, page - 1))}
                                        disabled={page === 1}
                                        className="flex h-7 w-7 items-center justify-center rounded border border-slate-200 text-slate-500 transition-colors hover:border-slate-400 hover:text-slate-800 disabled:cursor-not-allowed disabled:opacity-40"
                                    >
                                        <ChevronLeft className="h-3.5 w-3.5" />
                                    </button>
                                    <button
                                        type="button"
                                        onClick={() => goToPage(Math.min(totalPages, page + 1))}
                                        disabled={page === totalPages}
                                        className="flex h-7 w-7 items-center justify-center rounded border border-slate-200 text-slate-600 transition-colors hover:border-slate-400 hover:text-slate-900 disabled:cursor-not-allowed disabled:opacity-40"
                                    >
                                        <ChevronRight className="h-3.5 w-3.5" />
                                    </button>
                                </div>
                            </div>
                        )}
                    </>
                ) : (
                    <div className="flex flex-1 flex-col items-center justify-center gap-3 px-6 py-10 text-center">
                        <span className="flex h-10 w-10 items-center justify-center rounded-md bg-slate-100 text-slate-400">
                            <LayoutGrid className="h-5 w-5" />
                        </span>
                        <p className="text-sm text-slate-500">Chưa có danh mục nghề nào được duyệt.</p>
                        <Link
                            href="/jobs"
                            className="inline-flex items-center gap-1.5 text-sm font-medium text-[#0F766E] hover:underline"
                        >
                            <Search className="h-3.5 w-3.5" /> Xem tất cả việc làm
                        </Link>
                    </div>
                )}
            </div>

            {/* Bên phải: đổi giữa bảng giá trị nền tảng và danh mục con khi hover */}
            {hovered ? (
                <div className="flex flex-col overflow-y-auto bg-slate-50 p-6">
                    <p className="mb-3 text-xs font-semibold text-slate-500">
                        Chuyên ngành thuộc {hovered.title}
                    </p>

                    {hovered.children && hovered.children.length > 0 ? (
                        <div className="flex flex-wrap gap-2">
                            {hovered.children.map((child) => (
                                <Link
                                    key={child.id}
                                    href={`/jobs?category_ids=${child.id}`}
                                    className="rounded-md border border-slate-200 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 transition-colors hover:border-[#0F766E] hover:text-[#0F766E]"
                                >
                                    {child.title}
                                </Link>
                            ))}
                        </div>
                    ) : (
                        <div className="flex flex-1 flex-col items-center justify-center gap-2 py-6 text-center">
                            <p className="text-sm text-slate-400">Chưa có chuyên ngành con.</p>
                            <Link
                                href={`/jobs?category_ids=${hovered.id}`}
                                className="text-sm font-medium text-[#0F766E] hover:underline"
                            >
                                Xem tất cả tin {hovered.title}
                            </Link>
                        </div>
                    )}
                </div>
            ) : (
                <div className="flex flex-col justify-between bg-[#102E4A] p-7 text-white">
                    <div>
                        <p className="text-xs font-medium text-teal-300">
                            Cơ chế kiểm duyệt doanh nghiệp JVN
                        </p>
                        <h3 className="mt-2 text-lg font-bold leading-snug sm:text-xl">
                            Môi trường tuyển dụng minh bạch, không tin rác
                        </h3>
                        <p className="mt-2 text-sm leading-relaxed text-slate-300">
                            Mọi tin đăng đều trải qua sàng lọc nội dung tự động và chỉ doanh nghiệp đã duyệt giấy phép kinh doanh mới được phép tuyển dụng.
                        </p>
                    </div>

                    <div className="mt-6 grid grid-cols-1 gap-3 border-t border-white/10 pt-5 sm:grid-cols-3">
                        <div className="flex items-start gap-2">
                            <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-teal-400" />
                            <div>
                                <p className="text-xs font-semibold text-white">Xác thực 3 cấp</p>
                                <p className="text-[11px] text-slate-400">Kiểm duyệt GPKD</p>
                            </div>
                        </div>
                        <div className="flex items-start gap-2">
                            <FileCheck2 className="mt-0.5 h-4 w-4 shrink-0 text-teal-400" />
                            <div>
                                <p className="text-xs font-semibold text-white">Tải CV trực tiếp</p>
                                <p className="text-[11px] text-slate-400">Lưu trữ Cloud ký số</p>
                            </div>
                        </div>
                        <div className="flex items-start gap-2">
                            <BellRing className="mt-0.5 h-4 w-4 shrink-0 text-teal-400" />
                            <div>
                                <p className="text-xs font-semibold text-white">7 trạng thái hồ sơ</p>
                                <p className="text-[11px] text-slate-400">Cập nhật qua email</p>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
