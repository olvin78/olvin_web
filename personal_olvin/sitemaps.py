"""
Mapa del sitio para buscadores (Google, Bing...).
Se sirve en /sitemap.xml y lista: paginas fijas + cada post publicado del blog.
"""
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from applications.blog.models import Post


class StaticViewSitemap(Sitemap):
    """Paginas fijas del sitio (inicio, indice del blog)."""
    priority = 0.9
    changefreq = "monthly"

    def items(self):
        return ["home", "blog_index"]

    def location(self, item):
        return reverse(item)


class BlogPostSitemap(Sitemap):
    """Una entrada de sitemap por cada post de blog publicado."""
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return Post.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return reverse("blog_detail", args=[obj.slug])
