from rest_framework import serializers
from .models import Bulb


class BulbSerializer(serializers.ModelSerializer):
    """Serializer for converting Bulb model instances to and from JSON."""

    class Meta:
        model = Bulb
        fields = [
            'id',
            'model',
            'watt',
            'shape',
            'price',
            'color',
            'warranty_start',
            'warranty_end',
            'image',
        ]

    def validate(self, attrs):
        """Ensure warranty_end is not earlier than warranty_start."""
        warranty_start = attrs.get(
            'warranty_start',
            self.instance.warranty_start if self.instance else None,
        )
        warranty_end = attrs.get(
            'warranty_end',
            self.instance.warranty_end if self.instance else None,
        )
        if warranty_start and warranty_end and warranty_end < warranty_start:
            raise serializers.ValidationError({
                'warranty_end': 'Warranty end date cannot be earlier than warranty start date.'
            })
        return attrs
