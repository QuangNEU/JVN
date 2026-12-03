import axiosClient from "@/services/axios";
import type { CV, CVFormPayload } from "../types/cv";

interface SignedUploadResponse {
    signature: string;
    timestamp: number;
    api_key: string;
    cloud_name: string;
    folder: string;
    public_id: string;
    upload_url: string;
}

async function uploadCVDirectToCloudinary(file: File): Promise<string> {
    // Bước 1: Xin chữ ký tải lên từ backend qua BFF (không gửi file qua backend)
    const { data: sig } = await axiosClient.post<SignedUploadResponse>(
        "/resumes/cvs/upload-signature",
        {
            filename: file.name,
            file_size: file.size,
            content_type: file.type,
        }
    );

    // Bước 2: Gửi trực tiếp binary file từ trình duyệt lên Cloudinary
    const fd = new FormData();
    fd.append("file", file);
    fd.append("api_key", sig.api_key);
    fd.append("timestamp", String(sig.timestamp));
    fd.append("signature", sig.signature);
    fd.append("folder", sig.folder);
    fd.append("public_id", sig.public_id);

    const cloudRes = await fetch(sig.upload_url, {
        method: "POST",
        body: fd,
    });

    if (!cloudRes.ok) {
        const errBody = await cloudRes.json().catch(() => ({}));
        throw new Error(errBody?.error?.message || "Tải tệp CV lên Cloudinary thất bại.");
    }

    const cloudData = await cloudRes.json();
    return cloudData.public_id as string;
}

export const cvService = {
    list: async (): Promise<CV[]> => {
        const { data } = await axiosClient.get("/resumes/cvs");
        return data;
    },

    create: async (payload: CVFormPayload): Promise<CV> => {
        let filePublicId: string | undefined;
        if (payload.file) {
            filePublicId = await uploadCVDirectToCloudinary(payload.file);
        }

        // Bước 3: Chỉ gửi metadata JSON nhẹ về backend để lưu DB
        const { data } = await axiosClient.post("/resumes/cvs", {
            title: payload.title,
            level: payload.level,
            tag_ids: payload.tag_ids,
            ...(filePublicId ? { file_public_id: filePublicId } : {}),
        });
        return data;
    },

    update: async (id: number, payload: CVFormPayload): Promise<CV> => {
        let filePublicId: string | undefined;
        if (payload.file) {
            filePublicId = await uploadCVDirectToCloudinary(payload.file);
        }

        const { data } = await axiosClient.patch(`/resumes/cvs/${id}`, {
            title: payload.title,
            level: payload.level,
            tag_ids: payload.tag_ids,
            ...(filePublicId ? { file_public_id: filePublicId } : {}),
        });
        return data;
    },

    remove: async (id: number): Promise<void> => {
        await axiosClient.delete(`/resumes/cvs/${id}`);
    },

    setDefault: async (id: number): Promise<CV> => {
        const { data } = await axiosClient.post(`/resumes/cvs/${id}/set-default`);
        return data;
    },
};
