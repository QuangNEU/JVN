'use client';

import { useState, useRef, useEffect } from 'react';
import { createPortal } from 'react-dom';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { ChevronDown, User, Send, Heart, Building2, LogOut, FileText } from 'lucide-react';
import { useAuthStore } from '@/store/useAuthStore';
import { useQueryClient } from '@tanstack/react-query';
import NotificationBell from '@/features/notifications/components/NotificationBell';

const navItems = [
    {
        label: 'Việc làm',
        href: '/jobs',
        dropdown: [
            { label: 'Tất cả việc làm', href: '/jobs' },
            { label: 'Việc làm theo cấp độ', href: '/jobs?level=JUNIOR' },
            { label: 'Việc làm theo danh mục', href: '/jobs' },
        ],
    },
    { label: 'Tạo CV', href: '/cvs' },
    { label: 'Công ty', href: '/companies' },
];

export default function TopNavBar() {
    const { user, isAuthenticated, isLoading, logout } = useAuthStore();

    const [userMenuOpen, setUserMenuOpen] = useState(false);
    const [menuPosition, setMenuPosition] = useState({ top: 0, left: 0 });
    const avatarButtonRef = useRef<HTMLButtonElement>(null);
    const [openDropdown, setOpenDropdown] = useState<string | null>(null);
    const [navMenuPosition, setNavMenuPosition] = useState({ top: 0, left: 0 });

    const [mounted, setMounted] = useState(false);
    const router = useRouter();
    const queryClient = useQueryClient()
    useEffect(() => {
        setMounted(true);
    }, []);

    const handleOpenUserMenu = () => {
        if (avatarButtonRef.current) {
            const rect = avatarButtonRef.current.getBoundingClientRect();
            setMenuPosition({ top: rect.bottom, left: rect.left });
        }
        setUserMenuOpen(true);
    };

    const handleNavMouseEnter = (e: React.MouseEvent<HTMLDivElement>, label: string) => {
        const rect = e.currentTarget.getBoundingClientRect();
        setNavMenuPosition({ top: rect.bottom, left: rect.left });
        setOpenDropdown(label);
    };

    const handleLogout = async () => {
        try {
            await logout();
        }

        finally {
            setUserMenuOpen(false);
            queryClient.clear()
            router.push('/login');
        }
    };

    // Tìm dữ liệu dropdown đang được active
    const activeNavDropdown = navItems.find(item => item.label === openDropdown)?.dropdown;

    return (
        // Header vẫn giữ z-10 bình thường, để thanh Search có thể đè lên khi scroll
        <header className="sticky top-0 z-10 border-b border-slate-200 bg-white">
            <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
                {/* Logo */}
                <Link href="/" className="flex items-center gap-2.5">
                    <span className="flex h-8 w-8 items-center justify-center rounded-md bg-[#0B2545] text-sm font-bold tracking-tight text-white">
                        JVN
                    </span>
                    <span className="hidden text-sm font-semibold tracking-tight text-slate-900 sm:inline">
                        Tuyển dụng Việt Nam
                    </span>
                </Link>

                {/* Nav items */}
                <nav className="hidden items-center gap-1 md:flex">
                    {navItems.map((item) => (
                        <div
                            key={item.label}
                            className="relative"
                            onMouseEnter={(e) => item.dropdown && handleNavMouseEnter(e, item.label)}
                            onMouseLeave={() => item.dropdown && setOpenDropdown(null)}
                        >
                            <Link
                                href={item.href}
                                className="flex items-center gap-1 rounded-md px-3.5 py-2 text-sm font-medium text-slate-700 transition-colors hover:bg-slate-100 hover:text-[#0B2545]"
                            >
                                {item.label}
                                {item.dropdown && <ChevronDown className="h-3.5 w-3.5 text-slate-400" />}
                            </Link>
                        </div>
                    ))}
                </nav>

                {mounted && openDropdown && activeNavDropdown && createPortal(
                    <div
                        style={{ position: 'fixed', top: navMenuPosition.top, left: navMenuPosition.left, paddingTop: 8 }}
                        className="z-[100]"
                        onMouseEnter={() => setOpenDropdown(openDropdown)}
                        onMouseLeave={() => setOpenDropdown(null)}
                    >
                        <div className="flex w-56 flex-col rounded-lg border border-gray-100 bg-white py-2 shadow-lg">
                            {activeNavDropdown.map((sub) => (
                                <Link
                                    key={sub.label}
                                    href={sub.href}
                                    className="block px-4 py-2 text-sm text-gray-600 hover:bg-gray-50 hover:text-blue-600"
                                >
                                    {sub.label}
                                </Link>
                            ))}
                        </div>
                    </div>,
                    document.body
                )}


                {/* Auth area (Giữ nguyên như cũ của bạn) */}
                <div className="flex items-center gap-3">
                    <div>
                        <NotificationBell />
                    </div>
                    {isLoading ? (
                        <div className="flex items-center gap-3">
                            <div className="h-9 w-28 animate-pulse rounded-full bg-gray-200" />
                        </div>
                    ) : isAuthenticated && user ? (
                        <div
                            onMouseEnter={handleOpenUserMenu}
                            onMouseLeave={() => setUserMenuOpen(false)}
                        >
                            <button
                                ref={avatarButtonRef}
                                className="flex items-center gap-2 rounded-full border border-gray-200 py-1.5 pl-1.5 pr-3 hover:border-blue-300"
                            >
                                <span className="flex h-7 w-7 items-center justify-center rounded-full bg-blue-100 text-sm font-semibold text-blue-700">
                                    {user.name?.charAt(0).toUpperCase()}
                                </span>
                                <span className="text-sm font-medium text-gray-700">{user.name}</span>
                                <ChevronDown className="h-4 w-4 text-gray-400" />
                            </button>

                            {/* Portal cho User Menu */}
                            {mounted && userMenuOpen && createPortal(
                                <div
                                    style={{ position: 'fixed', top: menuPosition.top, left: menuPosition.left, paddingTop: 8 }}
                                    className="z-[100]"
                                    onMouseEnter={() => setUserMenuOpen(true)}
                                    onMouseLeave={() => setUserMenuOpen(false)}
                                >
                                    <div className="flex w-56 flex-col rounded-lg border border-gray-100 bg-white py-2 shadow-lg">
                                        <Link href="/profile" className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 transition-colors hover:bg-blue-50 hover:text-blue-600">
                                            <User className="h-4 w-4" /> Hồ sơ cá nhân
                                        </Link>
                                        <Link href="/applications" className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 transition-colors hover:bg-blue-50 hover:text-blue-600">
                                            <Send className="h-4 w-4" /> Việc làm đã ứng tuyển
                                        </Link>
                                        <Link href="/jobs/saved" className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 transition-colors hover:bg-blue-50 hover:text-blue-600">
                                            <Heart className="h-4 w-4" /> Việc làm đã lưu
                                        </Link>
                                        <Link href="/companies/following" className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 transition-colors hover:bg-blue-50 hover:text-blue-600">
                                            <Building2 className="h-4 w-4" /> Công ty đang theo dõi
                                        </Link>
                                        <Link href="/cvs" className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 transition-colors hover:bg-blue-50 hover:text-blue-600">
                                            <FileText className="h-4 w-4" /> Quản lý CV
                                        </Link>

                                        <hr className="my-1 mx-2 border-gray-100" />

                                        <button
                                            onClick={handleLogout}
                                            className="flex w-full items-center gap-2 px-4 py-2 text-left text-sm text-red-500 transition-colors hover:bg-red-50"
                                        >
                                            <LogOut className="h-4 w-4" /> Đăng xuất
                                        </button>
                                    </div>
                                </div>,
                                document.body
                            )}
                        </div>
                    ) : (
                        <>
                            <Link href="/register" className="rounded-md border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 transition-colors hover:border-slate-400 hover:bg-slate-50">
                                Đăng ký
                            </Link>
                            <Link href="/login" className="rounded-md bg-[#0B2545] px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-[#133863]">
                                Đăng nhập
                            </Link>
                        </>
                    )}
                </div>
            </div>
        </header>
    );
}