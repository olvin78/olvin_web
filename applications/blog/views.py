from django.shortcuts import render

# Create your views here.

from .models import Post
from django.shortcuts import render
from django.db.models import Q
from .models import Post, Tag

from django.shortcuts import render, get_object_or_404





def index(request):
    query = request.GET.get('q', '').strip()
    tag_slug = request.GET.get('tag', '').strip()

    # Todas las etiquetas disponibles que tienen posts publicados
    all_tags = Tag.objects.filter(posts__is_published=True).distinct().order_by("name")

    # Base: posts publicados
    base_qs = Post.objects.filter(is_published=True).order_by('-published_at')

    active_tag = None
    if tag_slug:
        active_tag = Tag.objects.filter(slug=tag_slug).first()
        if active_tag:
            base_qs = base_qs.filter(tags__slug=tag_slug)

    # Última publicación (dentro del filtro si hay tag)
    latest_post = base_qs.first()

    # Resto de posts (para tarjetas de abajo)
    posts_qs = base_qs
    if latest_post:
        posts_qs = posts_qs.exclude(id=latest_post.id)

    # Filtro por texto si hay búsqueda
    if query:
        posts_qs = posts_qs.filter(
            Q(title__icontains=query) |
            Q(excerpt__icontains=query) |
            Q(content__icontains=query)
        )

    recent_posts = posts_qs[:9]

    context = {
        "latest_post": latest_post,
        "recent_posts": recent_posts,
        "query": query,
        "results_count": posts_qs.count(),
        "all_tags": all_tags,
        "active_tag": active_tag,
    }
    return render(request, 'blog/index.html', context)




def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, is_published=True)

    # Posts relacionados por etiquetas
    related = Post.objects.filter(
        tags__in=post.tags.all()
    ).exclude(id=post.id).distinct()[:3]

    return render(request, "blog/detail.html", {
        "post": post,
        "related_posts": related,
        "content_blocks": build_content_blocks(post),
    })


def _html_to_text(s):
    """Convierte contenido HTML pegado en texto plano con párrafos."""
    import re, html as htmllib
    if '<' not in s:
        return s
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', s, flags=re.S | re.I)
    s = re.sub(r'<br\s*/?>', '\n\n', s, flags=re.I)
    s = re.sub(r'</(p|h[1-6]|li|div|blockquote)>', '\n\n', s, flags=re.I)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'\n{3,}', '\n\n', htmllib.unescape(s)).strip()


def build_content_blocks(post, max_images=3):
    """Divide el contenido en párrafos e intercala bloques de imágenes.

    Marcadores disponibles dentro del texto del artículo (en su propia línea):
      [imagenes]   -> bloque de imágenes en ese punto
      [imagenes:2] -> bloque con exactamente 2 imágenes
    Si no hay marcadores, se inserta uno automático a mitad del texto.
    """
    import re

    paragraphs = [p.strip() for p in re.split(r'\n{2,}', _html_to_text(post.content)) if p.strip()]

    # Imágenes disponibles: portadas de otros posts publicados
    image_pool = [
        {'url': p.main_image.url, 'caption': p.title}
        for p in Post.objects.filter(is_published=True).exclude(id=post.id).exclude(main_image='')
        if p.main_image
    ]

    marker_re = re.compile(r'^\[imagenes(?::(\d+))?\]$', re.IGNORECASE)
    has_markers = any(marker_re.match(p) for p in paragraphs)

    # Nº de imágenes por defecto: proporcional al largo del texto (1 a max_images)
    default_n = min(max_images, max(1, len(paragraphs) // 4))
    img_index = 0

    def take_images(n):
        nonlocal img_index
        imgs = [image_pool[(img_index + k) % len(image_pool)] for k in range(n)]
        img_index += n
        return imgs

    blocks = []
    inserted_grid = False
    for i, text in enumerate(paragraphs):
        m = marker_re.match(text)
        if m:
            n = int(m.group(1)) if m.group(1) else default_n
            n = max(1, min(n, max_images))
            blocks.append({'type': 'imggrid', 'count': n, 'images': take_images(n)})
            inserted_grid = True
        else:
            blocks.append({'type': 'text', 'text': text})
            # Inserción automática (solo si no hay marcadores en el texto)
            if not has_markers and not inserted_grid and image_pool and i + 1 == max(1, len(paragraphs) // 2):
                blocks.append({'type': 'imggrid', 'count': default_n,
                               'images': take_images(default_n)})
                inserted_grid = True

    return blocks