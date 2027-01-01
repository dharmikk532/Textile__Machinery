from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models

phone_validator = RegexValidator(
    regex=r'^(?=(?:.*\d){7,})[0-9+\-\s()]{7,20}$',
    message='Enter a valid phone number (7–20 characters with at least 7 digits; + - ( ) allowed).',
)


def validate_avatar_size(file_obj):
    max_mb = 5
    if file_obj.size > max_mb * 1024 * 1024:
        raise ValidationError(f'Avatar image must be smaller than {max_mb} MB.')


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    company_name = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=25, blank=True, validators=[phone_validator])
    country = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    avatar = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True,
        validators=[validate_avatar_size],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['user__username']
        verbose_name = 'User Profile'
        verbose_name_plural = 'User Profiles'

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} Profile'
