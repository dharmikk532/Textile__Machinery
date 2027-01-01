from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse
from django.utils.text import slugify


def validate_category_image(file_obj):
    if file_obj.size > 5 * 1024 * 1024:
        raise ValidationError('Category image must be smaller than 5 MB.')


class Category(models.Model):
    DIVISION_CHOICES = [
        ('textile_machinery', 'Textile Machinery'),
        ('industrial_equipment', 'Industrial Equipment'),
    ]

    ICON_CHOICES = [
        ('loom', 'Weaving / Loom'),
        ('spool', 'Spinning / Winding'),
        ('droplet', 'Dyeing & Finishing'),
        ('scissors', 'Cutting & Knitting'),
        ('layers', 'Non-Woven & Coating'),
        ('gauge', 'Quality & Testing'),
        ('cog', 'General Machinery'),
    ]

    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    division = models.CharField(
        max_length=30,
        choices=DIVISION_CHOICES,
        default='textile_machinery',
    )
    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to='categories/',
        blank=True,
        null=True,
        validators=[validate_category_image],
    )
    icon = models.CharField(max_length=30, choices=ICON_CHOICES, default='cog')
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('categories:detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name) or 'category'
            slug = base_slug
            counter = 2
            while Category.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
