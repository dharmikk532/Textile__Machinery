import os
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from categories.models import Category


def validate_machine_image(file_obj):
    if file_obj.size > 5 * 1024 * 1024:
        raise ValidationError('Image file must be smaller than 5 MB.')


def validate_brochure_file(file_obj):
    ext = os.path.splitext(file_obj.name)[1].lower()
    if ext != '.pdf':
        raise ValidationError('Brochure must be a PDF file (.pdf).')
    if file_obj.size > 10 * 1024 * 1024:
        raise ValidationError('Brochure PDF must be smaller than 10 MB.')


def validate_manufacture_year(value):
    max_year = timezone.now().year + 1
    if value < 1970 or value > max_year:
        raise ValidationError(f'Year of manufacture must be between 1970 and {max_year}.')


class Machinery(models.Model):
    CONDITION_CHOICES = [
        ('new', 'Brand New'),
        ('refurbished', 'Factory Refurbished'),
        ('used', 'Pre-Owned / Inspected'),
    ]

    STOCK_CHOICES = [
        ('available', 'Available'),
        ('limited', 'Limited Stock'),
        ('reserved', 'Reserved'),
        ('sold', 'Sold Out'),
    ]

    CURRENCY_CHOICES = [
        ('USD', 'USD ($)'),
        ('EUR', 'EUR (€)'),
        ('KRW', 'KRW (₩)'),
        ('INR', 'INR (₹)'),
    ]

    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    sku = models.CharField('SKU / Model Code', max_length=60, unique=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='machines',
    )
    brand = models.CharField(max_length=100)
    model_number = models.CharField(max_length=100)
    year_of_manufacture = models.PositiveIntegerField(
        validators=[validate_manufacture_year],
        default=2025,
    )
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='new')
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='USD')
    price_on_request = models.BooleanField(default=False)
    stock_status = models.CharField(max_length=20, choices=STOCK_CHOICES, default='available')
    short_description = models.CharField(max_length=260)
    description = models.TextField()
    main_image = models.ImageField(
        upload_to='machinery/',
        blank=True,
        null=True,
        validators=[validate_machine_image],
    )
    brochure = models.FileField(
        upload_to='brochures/',
        blank=True,
        null=True,
        validators=[validate_brochure_file],
    )
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-is_featured', '-created_at']
        verbose_name = 'Machinery Product'
        verbose_name_plural = 'Machinery Products'

    def __str__(self):
        return f'{self.name} ({self.sku})'

    def get_absolute_url(self):
        return reverse('machinery:detail', kwargs={'slug': self.slug})

    def get_price_display(self):
        if self.price_on_request or self.price is None:
            return 'Price on Request'
        symbols = {'USD': '$', 'EUR': '€', 'KRW': '₩', 'INR': '₹'}
        symbol = symbols.get(self.currency, f'{self.currency} ')
        if self.currency == 'KRW':
            return f'{symbol}{self.price:,.0f}'
        return f'{symbol}{self.price:,.2f}'

    def clean(self):
        super().clean()
        if not self.price_on_request and self.price is None:
            raise ValidationError(
                {'price': 'Provide a price or check "Price on request".'}
            )

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(f'{self.brand}-{self.name}') or slugify(self.name) or 'machine'
            slug = base_slug
            counter = 2
            while Machinery.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f'{base_slug}-{counter}'
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)


class MachineryImage(models.Model):
    machinery = models.ForeignKey(
        Machinery,
        on_delete=models.CASCADE,
        related_name='gallery',
    )
    image = models.ImageField(
        upload_to='machinery/gallery/',
        validators=[validate_machine_image],
    )
    alt_text = models.CharField(max_length=180, blank=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['display_order', 'id']
        verbose_name = 'Machinery Gallery Image'
        verbose_name_plural = 'Machinery Gallery Images'

    def __str__(self):
        return f'{self.machinery.name} – Image {self.pk}'
