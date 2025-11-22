from django import template

register = template.Library()

@register.filter(name='add_class')
def add_class(value, css_class):
    """Add a CSS class to the form field."""
    return value.as_widget(attrs={"class": css_class})

@register.filter(name='abs')
def abs_value(value):
    """Return the absolute value of a number."""
    try:
        return abs(float(value))
    except (ValueError, TypeError):
        return value