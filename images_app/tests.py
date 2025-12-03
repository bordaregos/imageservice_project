import io
from django.test import TestCase, override_settings
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.conf import settings
from pathlib import Path
from PIL import Image as PilImage

from .models import Image


def _create_test_image_bytes(format='PNG'):
    file = io.BytesIO()
    image = PilImage.new('RGB', (10, 10), (255, 0, 0))
    image.save(file, format=format)
    file.seek(0)
    return file.getvalue()


@override_settings(MEDIA_ROOT=Path(settings.BASE_DIR) / 'test_media')
class ImageApiTests(TestCase):
    def setUp(self):
        self.images_url = reverse('images_app:images')
        self.delete_url = reverse('images_app:image_delete')

    def tearDown(self):
        # Удаляем тестовые файлы
        media_root = Path(settings.MEDIA_ROOT)
        if media_root.exists():
            for p in media_root.rglob('*'):
                if p.is_file():
                    p.unlink()
            for p in sorted(media_root.rglob('*'), reverse=True):
                if p.is_dir():
                    p.rmdir()

    def test_upload_image_html(self):
        image_content = _create_test_image_bytes()
        uploaded = SimpleUploadedFile(
            'test.png', image_content, content_type='image/png'
        )

        response = self.client.post(
            self.images_url,
            data={'name': 'Test image', 'path': uploaded},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Image.objects.count(), 1)
        obj = Image.objects.first()
        self.assertEqual(obj.name, 'Test image')
        self.assertGreater(obj.size, 0)

    def test_upload_image_json(self):
        image_content = _create_test_image_bytes()
        uploaded = SimpleUploadedFile(
            'test.png', image_content, content_type='image/png'
        )
        response = self.client.post(
            self.images_url,
            data={'name': '', 'path': uploaded},
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.assertIn('path', data)

    def test_upload_with_same_filename_creates_unique_files(self):
        image_content = _create_test_image_bytes()
        for _ in range(2):
            uploaded = SimpleUploadedFile(
                'same_name.png', image_content, content_type='image/png'
            )
            self.client.post(
                self.images_url,
                data={'name': '', 'path': uploaded},
                follow=True,
            )
        self.assertEqual(Image.objects.count(), 2)
        paths = list(Image.objects.values_list('path', flat=True))
        self.assertEqual(len(paths), len(set(paths)))  # все пути уникальны

    def test_get_image_detail_html(self):
        image_content = _create_test_image_bytes()
        uploaded = SimpleUploadedFile(
            'detail.png', image_content, content_type='image/png'
        )
        response = self.client.post(
            self.images_url,
            data={'name': 'Detail image', 'path': uploaded},
            follow=True,
        )
        obj = Image.objects.first()
        url = reverse('images_app:image_detail', args=[obj.id])
        response = self.client.get(url)
        self.assertContains(response, 'Detail image')
        self.assertEqual(response.status_code, 200)

    def test_get_image_detail_json(self):
        image_content = _create_test_image_bytes()
        uploaded = SimpleUploadedFile(
            'detail_json.png', image_content, content_type='image/png'
        )
        self.client.post(
            self.images_url,
            data={'name': '', 'path': uploaded},
            follow=True,
        )
        obj = Image.objects.first()
        url = reverse('images_app:image_detail', args=[obj.id])
        response = self.client.get(
            url,
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['id'], obj.id)

    def test_delete_image_html(self):
        image_content = _create_test_image_bytes()
        uploaded = SimpleUploadedFile(
            'delete.png', image_content, content_type='image/png'
        )
        self.client.post(
            self.images_url,
            data={'name': 'Delete image', 'path': uploaded},
            follow=True,
        )
        obj = Image.objects.first()
        response = self.client.post(
            self.delete_url, data={'image_id': obj.id}, follow=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Image.objects.count(), 0)

    def test_delete_image_json(self):
        image_content = _create_test_image_bytes()
        uploaded = SimpleUploadedFile(
            'delete_json.png', image_content, content_type='image/png'
        )
        self.client.post(
            self.images_url,
            data={'name': '', 'path': uploaded},
            follow=True,
        )
        obj = Image.objects.first()
        response = self.client.post(
            self.delete_url,
            data={'image_id': obj.id},
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['status'], 'deleted')
