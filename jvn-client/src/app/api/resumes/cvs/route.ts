import { NextRequest, NextResponse } from "next/server";
import { cookies } from "next/headers";
import axios from "axios";
import { AUTH_KEYS } from "@/constants/auth";

export async function GET() {
    const cookiesStore = await cookies();
    const accessToken = cookiesStore.get(AUTH_KEYS.ACCESS_TOKEN)?.value;

    if (!accessToken) {
        return NextResponse.json({ error: "access Token not found" }, { status: 401 });
    }

    try {
        const djangoRes = await axios.get(`${process.env.API_URL}/resumes/cv/`, {
            headers: { Authorization: `Bearer ${accessToken}` },
        });
        return NextResponse.json(djangoRes.data);
    } catch (err: any) {
        return NextResponse.json(
            err.response?.data || { error: "Fetch failed" },
            { status: err.response?.status || 500 }
        );
    }
}

export async function POST(request: NextRequest) {
    const cookiesStore = await cookies();
    const accessToken = cookiesStore.get(AUTH_KEYS.ACCESS_TOKEN)?.value;

    if (!accessToken) {
        return NextResponse.json({ error: "access Token not found" }, { status: 401 });
    }

    try {
        const body = await request.json();
        const djangoRes = await axios.post(`${process.env.API_URL}/resumes/cv/`, body, {
            headers: { Authorization: `Bearer ${accessToken}` },
        });
        return NextResponse.json(djangoRes.data, { status: 201 });
    } catch (err: any) {
        return NextResponse.json(
            err.response?.data || { error: err.message || "Created failed" },
            { status: err.response?.status || 500 }
        );
    }
}
