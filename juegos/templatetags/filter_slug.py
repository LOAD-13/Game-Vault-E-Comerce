from django import template

register = template.Library()

@register.filter
def filter_by_slug(items, slug):
    for item in items:
        if getattr(item, 'slug', None) == slug:
            return item.nombre
    return ''
