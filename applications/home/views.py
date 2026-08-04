from django.http import HttpResponse
from django.shortcuts import render
from django.core.mail import send_mail
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from applications.portfolio.models import Project
from applications.technologies.models import Technology
from applications.blog.models import Post


def _base_context():
    return {
        'projects': Project.objects.all(),
        'technologies': Technology.objects.all(),
        'recent_posts': Post.objects.filter(is_published=True).order_by('-published_at')[:3],
    }


def index_view(request):
    return render(request, 'home/index.html', _base_context())


@csrf_exempt
def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')
        message = request.POST.get('message')

        full_message = f"""
Nombre: {name}
Email: {email}
Teléfono: {phone}
Mensaje:
{message}
"""
        try:
            send_mail(
                subject=f'📩 Nuevo mensaje de {name} web olvin',
                message=full_message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.DEFAULT_FROM_EMAIL],
                fail_silently=False,
            )
            return render(request, 'home/index.html', {**_base_context(), 'success': True})
        except Exception as e:
            return render(request, 'home/index.html', {
                **_base_context(),
                'error': f'❌ Hubo un error al enviar tu mensaje: {e}',
            })

    return render(request, 'home/index.html', _base_context())


def robots_txt(request):
    """robots.txt con la URL absoluta del sitemap (depende del dominio real)."""
    sitemap_url = request.build_absolute_uri('/sitemap.xml')
    lines = [
        'User-agent: *',
        'Allow: /',
        f'Sitemap: {sitemap_url}',
    ]
    return HttpResponse('\n'.join(lines), content_type='text/plain')
