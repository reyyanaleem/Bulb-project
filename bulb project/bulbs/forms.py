from django import forms
from .models import Bulb


class BulbForm(forms.ModelForm):
    """ModelForm for creating and editing Bulb inventory items."""

    class Meta:
        model = Bulb
        fields = [
            'model',
            'watt',
            'shape',
            'price',
            'color',
            'warranty_start',
            'warranty_end',
            'image',
        ]
        widgets = {
            'model': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., EcoGlow LED 12W',
            }),
            'watt': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'e.g., 12',
            }),
            'shape': forms.Select(attrs={
                'class': 'form-select',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': 'e.g., 4.99',
            }),
            'color': forms.Select(attrs={
                'class': 'form-select',
            }),
            'warranty_start': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'warranty_end': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*',
            }),
        }
