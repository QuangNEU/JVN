'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { LayoutDashboard, ListChecks, FileCheck2, LogOut, Briefcase, Flag, Users } from 'lucide-react';
import { useAuthStore } from '@/store/useAuthStore';

const navItems = [
    { label: 'Tổng quan', href: '/dashboard', icon: LayoutDashboard },
    { label: 'Duyệt danh mục', href: '/categories', icon: ListChecks },
    { label: 'Duyệt giấy phép KD', href: '/business-certs', icon: FileCheck2 },
    { label: 'Duyệt tin tuyển dụng', href: '/job-posts', icon: Briefcase },
    { label: 'Xử lý báo cáo', href: '/reports', icon: Flag },
    { label: 'Quản lý tài khoản', href: '/accounts', icon: Users },
];

export default function AdminSidebar() {
    const pathname = usePathname();
    const router = useRouter();
    const logout = useAuthStore((s) => s.logout);

    const handleLogout = async () => {
        await logout();
        router.push('/login');
    };

    return (
        <aside className="flex h-screen w-64 shrink-0 flex-col overflow-y-auto border-r border-slate-800 bg-[#0B2545] text-slate-300">
            <div className="flex items-center gap-2.5 border-b border-white/10 px-5 py-4">
                <span className="flex h-7 w-7 items-center justify-center rounded bg-teal-500 text-xs font-bold text-slate-950">
                    JVN
                </span>
                <div>
                    <p className="text-sm font-semibold text-white">Quản trị hệ thống</p>
                    <p className="text-[11px] text-slate-400">admin.jvn.com</p>
                </div>
            </div>

            <nav className="flex-1 space-y-0.5 p-3">
                {navItems.map((item) => {
                    const isActive = pathname === item.href || pathname?.startsWith(item.href + '/');
                    return (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={`flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors ${isActive
                                ? 'bg-white/15 text-white'
                                : 'text-slate-300 hover:bg-white/5 hover:text-white'
                                }`}
                        >
                            <item.icon className="h-4 w-4 shrink-0" />
                            {item.label}
                        </Link>
                    );
                })}
            </nav>

            <div className="border-t border-white/10 p-3">
                <button
                    onClick={handleLogout}
                    className="flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm font-medium text-slate-300 transition-colors hover:bg-red-500/15 hover:text-red-300"
                >
                    <LogOut className="h-4 w-4" />
                    Đăng xuất
                </button>
            </div>
        </aside>
    );
}
