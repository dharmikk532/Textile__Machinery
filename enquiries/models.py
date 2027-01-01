import secrets

from django.conf import settings
from django.core.validators import MinLengthValidator, MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone

from machinery.models import Machinery

phone_validator = RegexValidator(
    regex=r'^(?=(?:.*\d){7,})[0-9+\-\s()]{7,20}$',
    message='Enter a valid phone number (7–20 characters with at least 7 digits; + - ( ) allowed).',
)


def generate_reference_code():
    date_part = timezone.now().strftime('%Y%m%d')
    rand_part = secrets.token_hex(2).upper()
    return f'ENQ-{date_part}-{rand_part}'


class CustomerEnquiry(models.Model):
    ENQUIRY_TYPE_CHOICES = [
        ('quote', 'Price Quotation'),
        ('technical', 'Technical Specifications'),
        ('spare_parts', 'Spare Parts & Service'),
        ('general', 'General Enquiry'),
    ]

    CONTACT_METHOD_CHOICES = [
        ('email', 'Email'),
        ('phone', 'Phone Call'),
        ('whatsapp', 'WhatsApp'),
    ]

    STATUS_CHOICES = [
        ('new', 'New'),
        ('in_review', 'In Review'),
        ('quoted', 'Quoted'),
        ('closed', 'Closed'),
    ]

    reference_code = models.CharField(
        max_length=24,
        unique=True,
        editable=False,
        blank=True,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enquiries',
    )
    machinery = models.ForeignKey(
        Machinery,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='enquiries',
    )
    enquiry_type = models.CharField(max_length=20, choices=ENQUIRY_TYPE_CHOICES, default='quote')
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=25, validators=[phone_validator])
    company_name = models.CharField(max_length=150, blank=True)
    country = models.CharField(max_length=100, blank=True)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    budget = models.CharField(max_length=100, blank=True)
    preferred_contact = models.CharField(
        max_length=20,
        choices=CONTACT_METHOD_CHOICES,
        default='email',
    )
    subject = models.CharField(max_length=180)
    message = models.TextField(
        validators=[MinLengthValidator(10, 'Please provide at least 10 characters of detail.')]
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    staff_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Customer Enquiry'
        verbose_name_plural = 'Customer Enquiries'

    def __str__(self):
        return f'{self.reference_code} – {self.full_name} ({self.get_status_display()})'

    def get_absolute_url(self):
        return reverse('enquiries:detail', kwargs={'reference_code': self.reference_code})

    def save(self, *args, **kwargs):
        if not self.reference_code:
            code = generate_reference_code()
            while CustomerEnquiry.objects.filter(reference_code=code).exists():
                code = generate_reference_code()
            self.reference_code = code
        super().save(*args, **kwargs)
