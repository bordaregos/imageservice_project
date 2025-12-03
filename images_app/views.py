from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib import messages
from django.http import JsonResponse, HttpRequest, HttpResponse
from django.utils.text import slugify
from pathlib import Path
import uuid

from .models import Image
from .forms import ImageUploadForm


def make_unique_filename(filename: str) -> str:
    ext = Path(filename).suffix
    stem = Path(filename).stem
    return f"{slugify(stem) or 'image'}-{uuid.uuid4().hex}{ext}"


# todo декомпозировать!!!
def images_list_and_upload(request: HttpRequest) -> HttpResponse:
    """Страница загрузки и списка изображений (API: /images)."""
    if request.method == 'POST':
        form = ImageUploadForm(request.POST, request.FILES)
        if form.is_valid():
            image_obj = form.save(commit=False)
            uploaded_file = request.FILES['path']

            # Обработка коллизий имён: всегда делаем уникальное имя файла
            original_name = uploaded_file.name
            uploaded_file.name = make_unique_filename(uploaded_file.name)

            image_obj.name = image_obj.name or original_name
            image_obj.size = uploaded_file.size
            image_obj.path = uploaded_file
            image_obj.save()

            if request.headers.get('Accept') == 'application/json':
                return JsonResponse(
                    {
                        'id': image_obj.id,
                        'name': image_obj.name,
                        'path': image_obj.path.url,
                        'size': image_obj.size,
                        'date': image_obj.date.isoformat(),
                    },
                    status=201,
                )

            messages.success(request, 'Изображение успешно загружено.')
            return redirect(reverse('images_app:images'))
        else:
            if request.headers.get('Accept') == 'application/json':
                return JsonResponse({'errors': form.errors}, status=400)
    else:
        form = ImageUploadForm()

    images = Image.objects.order_by('-date')
    return render(
        request,
        'images_app/images.html',
        {
            'form': form,
            'images': images,
        },
    )


def image_detail(request: HttpRequest, pk: int) -> HttpResponse:
    """Получение изображения по id."""
    image = get_object_or_404(Image, pk=pk)

    if request.headers.get('Accept') == 'application/json':
        return JsonResponse(
            {
                'id': image.id,
                'name': image.name,
                'path': image.path.url,
                'size': image.size,
                'date': image.date.isoformat(),
            }
        )

    return render(
        request,
        'images_app/image_detail.html',
        {'image': image},
    )

# todo переделать под чистое удаление.
def image_delete(request: HttpRequest) -> HttpResponse:
    """Удаление изображения."""
    if request.method == 'POST':
        image_id = request.POST.get('image_id')
        image = get_object_or_404(Image, pk=image_id)


        if image.path:
            image.path.delete(save=False)

        image.delete()

        if request.headers.get('Accept') == 'application/json':
            return JsonResponse({'status': 'deleted', 'id': int(image_id)})

        messages.success(request, 'Изображение удалено.')
        return redirect(reverse('images_app:image_delete'))

    images = Image.objects.order_by('-date')
    return render(
        request,
        'images_app/image_delete.html',
        {'images': images},
    )
