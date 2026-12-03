from unittest.mock import patch
from django.test import TestCase, override_settings
from rest_framework import status
from rest_framework.test import APIClient

from applications.tests.utils import (
    TEST_CACHES_SETTING,
    make_company,
    make_cv,
    make_seeker,
)
from resumes.models import CV, Tag


@override_settings(
    CACHES=TEST_CACHES_SETTING,
    CLOUDINARY_STORAGE={
        "CLOUD_NAME": "demo_cloud",
        "API_KEY": "demo_key",
        "API_SECRET": "demo_secret",
    },
)
class TestSignedDirectCVUpload(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.seeker = make_seeker()
        self.other_seeker = make_seeker()
        self.company = make_company(verification_level=2)
        self.tag = Tag.objects.create(tag_name="Django")

    def test_generate_upload_signature_success_and_validations(self):
        # Non-seeker blocked (403)
        self.client.force_authenticate(user=self.company.account)
        res_403 = self.client.post("/api/resumes/cv/upload-signature/", {}, format="json")
        self.assertEqual(res_403.status_code, status.HTTP_403_FORBIDDEN)

        # Seeker succeeds
        self.client.force_authenticate(user=self.seeker.account)
        res_ok = self.client.post(
            "/api/resumes/cv/upload-signature/",
            {
                "filename": "my_cv.pdf",
                "file_size": 1024 * 500,
                "content_type": "application/pdf",
            },
            format="json",
        )
        self.assertEqual(res_ok.status_code, status.HTTP_200_OK)
        self.assertEqual(res_ok.data["cloud_name"], "demo_cloud")
        self.assertEqual(res_ok.data["api_key"], "demo_key")
        self.assertEqual(res_ok.data["folder"], "JVN/cvs")
        self.assertTrue(res_ok.data["public_id"].startswith(f"seeker_{self.seeker.account_id}_"))
        self.assertIn("signature", res_ok.data)
        self.assertNotIn("api_secret", res_ok.data)

        # Invalid extension (.exe)
        res_ext = self.client.post(
            "/api/resumes/cv/upload-signature/",
            {"filename": "malware.exe", "file_size": 1000, "content_type": "application/pdf"},
            format="json",
        )
        self.assertEqual(res_ext.status_code, status.HTTP_400_BAD_REQUEST)

        # Oversized (> 5MB)
        res_size = self.client.post(
            "/api/resumes/cv/upload-signature/",
            {"filename": "big.pdf", "file_size": 6 * 1024 * 1024, "content_type": "application/pdf"},
            format="json",
        )
        self.assertEqual(res_size.status_code, status.HTTP_400_BAD_REQUEST)

        # Invalid MIME type
        res_mime = self.client.post(
            "/api/resumes/cv/upload-signature/",
            {"filename": "fake.pdf", "file_size": 1000, "content_type": "application/x-msdownload"},
            format="json",
        )
        self.assertEqual(res_mime.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("resumes.services.cloudinary.uploader.destroy")
    def test_create_and_update_cv_with_signed_public_id_and_anti_spoofing(self, mock_destroy):
        self.client.force_authenticate(user=self.seeker.account)
        valid_public_id = f"JVN/cvs/seeker_{self.seeker.account_id}_abcdef123456"

        # Missing both file and file_public_id -> 400
        res_missing = self.client.post(
            "/api/resumes/cv/",
            {"title": "No File CV", "level": "JUNIOR"},
            format="json",
        )
        self.assertEqual(res_missing.status_code, status.HTTP_400_BAD_REQUEST)

        # Spoofed public_id belonging to another seeker -> 400
        res_spoof = self.client.post(
            "/api/resumes/cv/",
            {
                "title": "Spoofed CV",
                "level": "JUNIOR",
                "file_public_id": f"JVN/cvs/seeker_{self.other_seeker.account_id}_hack123",
            },
            format="json",
        )
        self.assertEqual(res_spoof.status_code, status.HTTP_400_BAD_REQUEST)

        # Valid signed public_id -> creates CV cleanly without binary upload to backend
        res_create = self.client.post(
            "/api/resumes/cv/",
            {
                "title": "Direct Cloud CV",
                "level": "JUNIOR",
                "file_public_id": valid_public_id,
                "tag_ids": [self.tag.id],
            },
            format="json",
        )
        self.assertEqual(res_create.status_code, status.HTTP_200_OK)
        cv = CV.objects.get(title="Direct Cloud CV")
        self.assertEqual(cv.file.name, valid_public_id)

        # Update CV with a new signed public_id -> destroys old file on Cloudinary
        new_public_id = f"JVN/cvs/seeker_{self.seeker.account_id}_999999888888"
        res_update = self.client.patch(
            f"/api/resumes/cv/{cv.id}/update",
            {"title": "Direct Cloud CV v2", "file_public_id": new_public_id},
            format="json",
        )
        self.assertEqual(res_update.status_code, status.HTTP_200_OK)
        cv.refresh_from_db()
        self.assertEqual(cv.file.name, new_public_id)
        mock_destroy.assert_called_once_with(valid_public_id)

    @patch("resumes.services.cloudinary.uploader.destroy", side_effect=Exception("Cloud down"))
    def test_resumes_edge_cases_and_permissions(self, _mock_destroy):
        cv = make_cv(seeker=self.seeker)

        # Company cannot create/delete/set-default CV
        self.client.force_authenticate(user=self.company.account)
        self.assertEqual(
            self.client.post(
                "/api/resumes/cv/",
                {"title": "X", "level": "JUNIOR", "file_public_id": f"JVN/cvs/seeker_{self.company.account_id}_x"},
                format="json",
            ).status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(self.client.delete(f"/api/resumes/cv/{cv.id}/").status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.post(f"/api/resumes/cv/{cv.id}/set-default/").status_code, status.HTTP_403_FORBIDDEN)

        # Other seeker cannot view/set-default/delete
        self.client.force_authenticate(user=self.other_seeker.account)
        self.assertEqual(self.client.get(f"/api/resumes/cv/{cv.id}/").status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.post(f"/api/resumes/cv/{cv.id}/set-default/").status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.delete(f"/api/resumes/cv/{cv.id}/").status_code, status.HTTP_403_FORBIDDEN)

        # Owner can view detail, update with invalid tag_id fails 400, delete handles cloudinary error gracefully
        self.client.force_authenticate(user=self.seeker.account)
        self.assertEqual(self.client.get(f"/api/resumes/cv/{cv.id}/").status_code, status.HTTP_200_OK)
        self.assertEqual(
            self.client.patch(f"/api/resumes/cv/{cv.id}/update", {"tag_ids": [99999]}, format="json").status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(self.client.delete(f"/api/resumes/cv/{cv.id}/").status_code, status.HTTP_200_OK)
