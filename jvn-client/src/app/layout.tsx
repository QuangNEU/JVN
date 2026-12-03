import type { Metadata } from "next";
import { Be_Vietnam_Pro, JetBrains_Mono } from "next/font/google";
import "./globals.css";
import AuthInitalizer from "@/components/providers/AuthInitializer";
import { GoogleOAuthProvider } from "@react-oauth/google";
import { QueryProvider } from "@/components/providers/QueryProvider";

const beVietnamPro = Be_Vietnam_Pro({
  variable: "--font-be-vietnam",
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600", "700"],
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  variable: "--font-jetbrains-mono",
  subsets: ["latin"],
  weight: ["400", "500"],
  display: "swap",
});

export const metadata: Metadata = {
  title: "JVN — Nền tảng tuyển dụng trực tuyến",
  description: "Kết nối ứng viên và doanh nghiệp đã xác thực tại Việt Nam.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="vi"
      className={`${beVietnamPro.variable} ${jetbrainsMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-[#F5F6F8] text-slate-900 font-sans">
        <GoogleOAuthProvider clientId={process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID as string}>
          <QueryProvider>
            <AuthInitalizer>
              {children}
            </AuthInitalizer>
          </QueryProvider>
        </GoogleOAuthProvider>
      </body>
    </html>
  );
}
