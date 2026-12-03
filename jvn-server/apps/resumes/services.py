import os
import time
import uuid
import cloudinary.uploader
import cloudinary.utils
from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied, ValidationError

from accounts.models import Account
from core.permission import get_owned_or_403
from core.validator import validate_file
from .models import CV, Tag

CV_UPLOAD_FOLDER = "JVN/cvs"
ALLOWED_CV_EXTENSIONS = {".pdf", ".doc", ".docx"}
ALLOWED_CV_MIME_TYPES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
MAX_CV_SIZE_BYTES = 5 * 1024 * 1024


def generate_cv_upload_signature_service(*, user: Account, data: dict) -> dict:
    """Ký tham số upload trực tiếp lên Cloudinary (Signed Direct Upload).
    Backend KHÔNG nhận binary file; chỉ kiểm tra metadata, sinh public_id gắn theo user
    và ký bằng CLOUDINARY_API_SECRET để frontend gửi thẳng lên Cloudinary.
    """
    if user.role != Account.ROLE_CHOICES.SEEKER:
        raise PermissionDenied({'detail': 'Chỉ ứng viên mới được phép xin chữ ký tải CV.'})

    filename = data.get('filename', 'cv.pdf')
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_CV_EXTENSIONS:
        raise ValidationError({'filename': f'Định dạng tệp không hợp lệ ({ext}). Chỉ chấp nhận PDF, DOC, DOCX.'})

    file_size = data.get('file_size')
    if file_size and file_size > MAX_CV_SIZE_BYTES:
        raise ValidationError({'file_size': 'Kích thước tệp vượt quá giới hạn 5 MB.'})

    content_type = data.get('content_type', 'application/pdf')
    if content_type not in ALLOWED_CV_MIME_TYPES:
        raise ValidationError({'content_type': 'Loại MIME không hợp lệ cho tệp CV.'})

    cloud_cfg = getattr(settings, 'CLOUDINARY_STORAGE', {})
    cloud_name = cloud_cfg.get('CLOUD_NAME') or os.environ.get('CLOUDINARY_CLOUD_NAME', '')
    api_key = cloud_cfg.get('API_KEY') or os.environ.get('CLOUDINARY_API_KEY', '')
    api_secret = cloud_cfg.get('API_SECRET') or os.environ.get('CLOUDINARY_API_SECRET', '')

    timestamp = int(time.time())
    public_id = f"seeker_{user.id}_{uuid.uuid4().hex[:12]}"
    params_to_sign = {
        'folder': CV_UPLOAD_FOLDER,
        'public_id': public_id,
        'timestamp': timestamp,
    }
    signature = cloudinary.utils.api_sign_request(params_to_sign, api_secret)

    return {
        'signature': signature,
        'timestamp': timestamp,
        'api_key': api_key,
        'cloud_name': cloud_name,
        'folder': CV_UPLOAD_FOLDER,
        'public_id': public_id,
        'upload_url': f"https://api.cloudinary.com/v1_1/{cloud_name}/auto/upload",
    }


def _validate_signed_public_id(*, user: Account, public_id: str) -> str:
    """Chống giả mạo URL/public_id của người khác khi frontend gửi metadata sau upload."""
    expected_prefix = f"{CV_UPLOAD_FOLDER}/seeker_{user.id}_"
    if ".." in public_id or not public_id.startswith(expected_prefix):
        raise ValidationError({'file_public_id': 'Mã tệp CV không hợp lệ hoặc không thuộc quyền sở hữu của bạn.'})
    return public_id


@transaction.atomic
def create_cv_service(*, user: Account, data: dict):
    if user.role != Account.ROLE_CHOICES.SEEKER:
        raise ValidationError({'detail': 'Chi ung vien moi co the tai len CV'})

    file_obj = data.get('file')
    file_public_id = data.get('file_public_id')

    if file_public_id:
        file_value = _validate_signed_public_id(user=user, public_id=file_public_id)
    elif file_obj:
        validate_file(file_obj)
        file_value = file_obj
    else:
        raise ValidationError({'file': 'Vui lòng cung cấp tệp CV.'})

    job_seeker = user.jobseeker
    cv = CV.objects.create(
        job_seeker=job_seeker,
        title=data.get('title'),
        level=data.get('level'),
        file=file_value,
    )
    tag_ids = data.get('tag_ids')
    if tag_ids:
        tags = Tag.objects.filter(id__in=tag_ids)
        cv.tags.set(tags)
    return cv


@transaction.atomic
def delete_cv_service(*, user: Account, cv_id: int):
    if user.role != Account.ROLE_CHOICES.SEEKER:
        raise PermissionDenied({'detail': 'Chi ung vien moi co the xoa CV'})
    jobseeker = user.jobseeker
    cv = get_object_or_404(CV, id=cv_id)
    if cv.job_seeker != jobseeker:
        raise PermissionDenied({'detail': 'Chi co chu so huu moi co the xoa'})
    if cv.file:
        try:
            cloudinary.uploader.destroy(cv.file.name)
        except Exception as e:
            print(f'Lỗi {e}: Không thể xóa file trên cloudinary')
    cv.delete()
    return True


@transaction.atomic
def set_default_service(*, user: Account, cv_id: int):
    if not hasattr(user, 'jobseeker'):
        raise PermissionDenied({'detail': 'Khong co quyen han'})
    job_seeker = user.jobseeker

    cv = get_object_or_404(CV, id=cv_id)
    if cv.job_seeker != job_seeker:
        raise PermissionDenied({'detail': 'Khong co quyen han'})

    CV.objects.filter(job_seeker=job_seeker, is_default=True).update(is_default=False)
    cv.is_default = True
    cv.save(update_fields=['is_default'])
    return cv


@transaction.atomic
def update_cv_service(*, user: Account, data: dict, cv_id: int):
    cv = get_object_or_404(CV, id=cv_id)
    get_owned_or_403(user=user, profile_attr='jobseeker', obj=cv, owner_field='job_seeker')

    new_file_value = None
    if 'file_public_id' in data:
        public_id = data.pop('file_public_id')
        if public_id:
            new_file_value = _validate_signed_public_id(user=user, public_id=public_id)
    elif 'file' in data:
        new_file = data.pop('file')
        if new_file:
            validate_file(new_file)
            new_file_value = new_file

    if new_file_value is not None:
        if cv.file:
            try:
                cloudinary.uploader.destroy(cv.file.name)
            except Exception as e:
                print(f'Loi {e} khong the xoa file cu tren cloudinary')
        cv.file = new_file_value

    for field, value in data.items():
        if field != 'tag_ids':
            setattr(cv, field, value)
    cv.save()

    if 'tag_ids' in data:
        tag_ids = data['tag_ids']
        tags = Tag.objects.filter(id__in=tag_ids)
        if tags.count() != len(set(tag_ids)):
            raise ValidationError({'tag_ids': 'Mot so tag_id khong ton tai'})
        cv.tags.set(tags)

    return cv


def public_cv_service(*, user: Account, cv_id: int):
    cv = get_object_or_404(CV, id=cv_id)
    get_owned_or_403(user=user, profile_attr='jobseeker', obj=cv, owner_field='job_seeker')
    cv.is_public = not cv.is_public
    cv.save(update_fields=['is_public'])
    return cv
