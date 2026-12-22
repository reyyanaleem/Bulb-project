from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Bulb(models.Model):
    """Represents an energy-saving bulb product in the inventory."""

    SHAPE_CHOICES = [
        ('Round', 'Round'),
        ('Candle', 'Candle'),
        ('Spiral', 'Spiral'),
        ('Globe', 'Globe'),
        ('Tube', 'Tube'),
    ]

    COLOR_CHOICES = [
        ('White', 'White'),
        ('Warm White', 'Warm White'),
        ('Cool White', 'Cool White'),
        ('Yellow', 'Yellow'),
    ]

    model = models.CharField(max_length=100)
    watt = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    shape = models.CharField(max_length=20, choices=SHAPE_CHOICES)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
    )
    color = models.CharField(max_length=20, choices=COLOR_CHOICES)
    warranty_start = models.DateField()
    warranty_end = models.DateField()
    image = models.ImageField(upload_to='bulbs/', blank=True, null=True)

    class Meta:
        ordering = ['model']

    def clean(self):
        """Ensure warranty_end is not earlier than warranty_start."""
        super().clean()
        if self.warranty_start and self.warranty_end:
            if self.warranty_end < self.warranty_start:
                raise ValidationError({
                    'warranty_end': 'Warranty end date cannot be earlier than warranty start date.'
                })

    def __str__(self):
        return self.model
