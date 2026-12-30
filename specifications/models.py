from django.db import models

from machinery.models import Machinery


class SpecificationGroup(models.Model):
    name = models.CharField(max_length=100, unique=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['display_order', 'name']
        verbose_name = 'Specification Group'
        verbose_name_plural = 'Specification Groups'

    def __str__(self):
        return self.name


class SpecificationDefinition(models.Model):
    group = models.ForeignKey(
        SpecificationGroup,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='definitions',
    )
    name = models.CharField(max_length=120)
    unit = models.CharField(max_length=40, blank=True, help_text='e.g. rpm, kW, cm, kg')
    description = models.CharField(max_length=220, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['group__display_order', 'display_order', 'name']
        unique_together = ('group', 'name')
        verbose_name = 'Specification Definition'
        verbose_name_plural = 'Specification Definitions'

    def __str__(self):
        if self.unit:
            return f'{self.name} ({self.unit})'
        return self.name


class MachinerySpecification(models.Model):
    machinery = models.ForeignKey(
        Machinery,
        on_delete=models.CASCADE,
        related_name='specifications',
    )
    specification = models.ForeignKey(
        SpecificationDefinition,
        on_delete=models.PROTECT,
        related_name='machine_values',
    )
    value = models.CharField(max_length=160)
    notes = models.CharField(max_length=200, blank=True)

    class Meta:
        ordering = [
            'specification__group__display_order',
            'specification__display_order',
            'specification__name',
        ]
        unique_together = ('machinery', 'specification')
        verbose_name = 'Machinery Specification'
        verbose_name_plural = 'Machinery Specifications'

    def __str__(self):
        unit = f' {self.specification.unit}' if self.specification.unit else ''
        return f'{self.machinery.name}: {self.specification.name} = {self.value}{unit}'

    def formatted_value(self):
        if self.specification.unit:
            return f'{self.value} {self.specification.unit}'
        return self.value
