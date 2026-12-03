'use client';

import { useState, useRef } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { MapPin, Clock, Briefcase } from 'lucide-react';
import { JobPost } from '@/features/jobs/types/jobs';

function formatSalary(job: JobPost) {
    if (job.is_negotiable) return 'Thỏa thuận';
    const min = job.salary_min ? Number(job.salary_min).toLocaleString('vi-VN') : null;
    const max = job.salary_max ? Number(job.salary_max).toLocaleString('vi-VN') : null;
    if (min && max) return `${min} – ${max} ${job.currency}`;
    if (min) return `Từ ${min} ${job.currency}`;
    if (max) return `Đến ${max} ${job.currency}`;
    return 'Thỏa thuận';
}

function timeAgo(dateStr: string | null) {
    if (!dateStr) return '';
    const days = Math.floor((Date.now() - new Date(dateStr).getTime()) / (1000 * 60 * 60 * 24));
    if (days <= 0) return 'Hôm nay';
    if (days === 1) return 'Hôm qua';
    if (days < 30) return `${days} ngày trước`;
    return new Date(dateStr).toLocaleDateString('vi-VN');
}

function getCompanyInitials(name?: string) {
    if (!name) return 'JV';
    const parts = name.trim().split(/\s+/);
    if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
    return (parts[0][0] + parts[1][0]).toUpperCase();
}

const PANEL_WIDTH = 400;
const PANEL_GAP = 14;

export default function JobGridCard({ job, isApplied = false }: { job: JobPost; isApplied?: boolean }) {
    const router = useRouter();
    const cardRef = useRef<HTMLAnchorElement>(null);
    const closeTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
    const [isOpen, setIsOpen] = useState(false);
    const [pos, setPos] = useState<{ top: number; left: number; openLeft: boolean } | null>(null);

    const clearCloseTimer = () => {
        if (closeTimer.current) {
            clearTimeout(closeTimer.current);
            closeTimer.current = null;
        }
    };

    const scheduleClose = () => {
        clearCloseTimer();
        closeTimer.current = setTimeout(() => setIsOpen(false), 120);
    };

    const handleEnter = () => {
        clearCloseTimer();
        if (!cardRef.current) return;
        const rect = cardRef.current.getBoundingClientRect();
        const viewportWidth = window.innerWidth;
        const viewportHeight = window.innerHeight;

        const openLeft = rect.right + PANEL_GAP + PANEL_WIDTH > viewportWidth;
        const left = openLeft ? rect.left - PANEL_WIDTH - PANEL_GAP : rect.right + PANEL_GAP;

        const estimatedHeight = 380;
        let top = rect.top;
        if (top + estimatedHeight > viewportHeight - 16) {
            top = Math.max(16, viewportHeight - estimatedHeight - 16);
        }

        setPos({ top, left, openLeft });
        setIsOpen(true);
    };

    const initials = getCompanyInitials(job.company_name);

    return (
        <>
            <Link
                ref={cardRef}
                href={`/jobs/${job.id}`}
                onMouseEnter={handleEnter}
                onMouseLeave={scheduleClose}
                className="group flex h-full flex-col rounded-lg border border-slate-200 bg-white p-4 transition-colors hover:border-[#0B2545]/40"
            >
                <div className="flex items-start gap-3">
                    <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-md border border-slate-200 bg-slate-50 text-xs font-bold tracking-wide text-[#0B2545]">
                        {initials}
                    </div>
                    <div className="min-w-0 flex-1">
                        <h3 className="line-clamp-2 text-sm font-semibold leading-snug text-slate-900 group-hover:text-[#0F766E]">
                            {job.title}
                        </h3>
                        <p className="mt-0.5 truncate text-xs text-slate-500">{job.company_name}</p>
                    </div>
                </div>

                <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-slate-600">
                    <span className="inline-flex items-center gap-1 rounded bg-slate-100 px-2 py-0.5">
                        <MapPin className="h-3 w-3 text-slate-400" />
                        {job.company_province || 'Toàn quốc'}
                    </span>
                    {job.level && (
                        <span className="rounded bg-slate-100 px-2 py-0.5 text-slate-600">
                            {job.level}
                        </span>
                    )}
                    {isApplied && (
                        <span className="rounded bg-teal-50 px-2 py-0.5 font-medium text-[#0F766E]">
                            Đã ứng tuyển
                        </span>
                    )}
                </div>

                <div className="mt-auto flex items-center justify-between border-t border-slate-100 pt-3">
                    <span className="text-sm font-semibold tabular-nums text-[#0F766E]">
                        {formatSalary(job)}
                    </span>
                    <span className="flex items-center gap-1 text-xs text-slate-400">
                        <Clock className="h-3 w-3" /> {timeAgo(job.date_posted)}
                    </span>
                </div>
            </Link>

            {isOpen && pos && (
                <div
                    onMouseEnter={clearCloseTimer}
                    onMouseLeave={scheduleClose}
                    style={{ position: 'fixed', top: pos.top, left: pos.left, width: PANEL_WIDTH }}
                    className="z-50 hidden overflow-hidden rounded-lg border border-slate-200 bg-white shadow-xl lg:block"
                >
                    <div className="max-h-[70vh] overflow-y-auto p-5">
                        <div className="flex items-start gap-3">
                            <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-md border border-slate-200 bg-slate-50 text-xs font-bold text-[#0B2545]">
                                {initials}
                            </div>
                            <div className="min-w-0">
                                <h4 className="text-sm font-bold leading-snug text-slate-900">{job.title}</h4>
                                <p className="mt-0.5 text-xs text-slate-500">{job.company_name}</p>
                            </div>
                        </div>

                        <p className="mt-3 text-base font-bold tabular-nums text-[#0F766E]">{formatSalary(job)}</p>

                        <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-600">
                            <span className="flex items-center gap-1 rounded bg-slate-100 px-2.5 py-1">
                                <MapPin className="h-3.5 w-3.5 text-slate-400" /> {job.company_province || 'Chưa cập nhật'}
                            </span>
                            <span className="flex items-center gap-1 rounded bg-slate-100 px-2.5 py-1">
                                <Briefcase className="h-3.5 w-3.5 text-slate-400" /> {job.experience_requirement}
                            </span>
                        </div>

                        <div className="mt-4 border-t border-slate-100 pt-3">
                            <p className="mb-1.5 text-xs font-semibold text-slate-500">Mô tả công việc</p>
                            <p className="line-clamp-5 text-sm leading-relaxed text-slate-600">{job.descriptions}</p>
                        </div>
                    </div>

                    <div className="flex gap-2 border-t border-slate-200 bg-slate-50 p-3.5">
                        <button
                            onClick={(e) => { e.preventDefault(); router.push(`/jobs/${job.id}`); }}
                            className="flex-1 rounded-md border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
                        >
                            Xem chi tiết
                        </button>
                        <button
                            onClick={(e) => {
                                e.preventDefault();
                                if (isApplied) return;
                                router.push(`/jobs/${job.id}`);
                            }}
                            disabled={isApplied}
                            className={`flex-1 rounded-md px-4 py-2 text-sm font-medium ${isApplied
                                ? 'cursor-not-allowed bg-slate-200 text-slate-500'
                                : 'bg-[#0B2545] text-white hover:bg-[#133863]'
                                }`}
                        >
                            {isApplied ? 'Đã ứng tuyển' : 'Ứng tuyển ngay'}
                        </button>
                    </div>
                </div>
            )}
        </>
    );
}
