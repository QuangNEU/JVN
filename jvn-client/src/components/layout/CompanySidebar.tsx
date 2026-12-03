'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, Briefcase, Users, Building2, Tags } from 'lucide-react';
import VerificationLevelWidget from '@/features/accounts/components/VerificationLevelWidget';

const navItems = [
    { label: 'Tổng quan', href: '/dashboard', icon: LayoutDashboard },
    { label: 'Tin tuyển dụng', href: '/jobs', icon: Briefcase },
    { label: 'Ứng viên', href: '/applicants', icon: Users },
    { label: 'Hồ sơ công ty', href: '/profile', icon: Building2 },
    { label: 'Đề xuất danh mục', href: '/category', icon: Tags },
];

export default function CompanySidebar({
    isOpen, onClose,
}: { isOpen: boolean; onClose: () => void }) {
    const pathname = usePathname();

    return (
        <>
            {isOpen && (
                <div className="fixed inset-0 z-30 bg-slate-900/40 lg:hidden" onClick={onClose} />
            )}

            <aside
                className={`fixed left-0 top-16 z-30 h-[calc(100vh-4rem)] w-64 overflow-y-auto border-r border-slate-200 bg-white transition-transform lg:static lg:translate-x-0 ${isOpen ? 'translate-x-0' : '-translate-x-full'
                    }`}
            >
                <div className="border-b border-slate-200">
                    <VerificationLevelWidget />
                </div>
                <nav className="space-y-0.5 p-3">
                    {navItems.map((item) => {
                        const isActive = pathname === item.href || pathname?.startsWith(item.href + '/');
                        return (
                            <Link
                                key={item.href}
                                href={item.href}
                                onClick={onClose}
                                className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors ${isActive
                                    ? 'bg-[#0B2545] text-white'
                                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                                    }`}
                            >
                                <item.icon className="h-4 w-4" />
                                {item.label}
                            </Link>
                        );
                    })}
                </nav>
            </aside>
        </>
    );
}
