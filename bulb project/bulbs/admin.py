from django.contrib import admin
from .models import Bulb


@admin.register(Bulb)
class BulbAdmin(admin.ModelAdmin):
    list_display = ('model', 'watt', 'shape', 'color', 'price', 'warranty_start', 'warranty_end')
    list_filter = ('shape', 'color')
    search_fields = ('model',)
