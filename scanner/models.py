from django.db import models
import json


class NameReport(models.Model):
    business_name = models.CharField(max_length=200)
    email = models.EmailField(blank=True, null=True)
    brand_risk_score = models.IntegerField(default=0)
    trademark_risk = models.JSONField(default=dict)
    domain_availability = models.JSONField(default=dict)
    social_handles = models.JSONField(default=dict)
    seo_collision = models.JSONField(default=dict)
    summary = models.TextField(blank=True)
    raw_analysis = models.JSONField(default=dict)
    stripe_session_id = models.CharField(max_length=255, blank=True, null=True)
    paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Name Report'
        verbose_name_plural = 'Name Reports'

    def __str__(self):
        return f"{self.business_name} (Score: {self.brand_risk_score})"
