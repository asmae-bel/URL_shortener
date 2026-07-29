import random
import string
import json

from django.http import JsonResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.urls import reverse

from .models import URLMapping

CODE_LENGTH = 6
ALPHABET = string.ascii_letters + string.digits


def generate_short_code(length=CODE_LENGTH):
    """Generate a random short code, retrying on the rare collision."""
    while True:
        code = ''.join(random.choices(ALPHABET, k=length))
        if not URLMapping.objects.filter(short_code=code).exists():
            return code


def index(request):
    """Basic frontend: a form to submit a URL and a list of recently created ones."""
    recent = URLMapping.objects.order_by('-created_at')[:10]
    context = {
        'recent': recent,
        'base_url': request.build_absolute_uri('/'),
    }
    return render(request, 'shortener/index.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def shorten_url(request):
    """
    API endpoint: accepts a long URL, returns a unique short code + short URL.

    Accepts either JSON body {"url": "..."} or a normal form POST with
    field name "url" (so it works both from curl/JSON clients and from
    the simple HTML form below).
    """
    long_url = None

    if request.content_type == 'application/json':
        try:
            data = json.loads(request.body.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({'error': 'Invalid JSON body'}, status=400)
        long_url = data.get('url')
    else:
        long_url = request.POST.get('url')

    if not long_url:
        return JsonResponse({'error': 'Missing "url" field'}, status=400)

    # Reuse an existing mapping for the same long URL instead of duplicating it
    existing = URLMapping.objects.filter(original_url=long_url).first()
    if existing:
        mapping = existing
    else:
        mapping = URLMapping.objects.create(
            original_url=long_url,
            short_code=generate_short_code(),
        )

    short_path = reverse('redirect_short', args=[mapping.short_code])
    short_url = request.build_absolute_uri(short_path)

    return JsonResponse({
        'original_url': mapping.original_url,
        'short_code': mapping.short_code,
        'short_url': short_url,
    }, status=201)


def redirect_short(request, short_code):
    """Redirect route: /<short_code> -> original long URL."""
    mapping = get_object_or_404(URLMapping, short_code=short_code)
    mapping.hits += 1
    mapping.save(update_fields=['hits'])
    return HttpResponseRedirect(mapping.original_url)
