from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import NameReport


@admin.register(NameReport)
class NameReportAdmin(ModelAdmin):
    list_display = ['business_name', 'brand_risk_score', 'paid', 'created_at']
    list_filter = ['paid', 'created_at']
    search_fields = ['business_name', 'email']
    readonly_fields = ['created_at', 'updated_at']
