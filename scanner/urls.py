from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('scan/', views.scan_name, name='scan_name'),
    path('report/<int:report_id>/process/', views.process_report, name='process_report'),
    path('report/<int:report_id>/', views.view_report, name='view_report'),
    path('webhooks/stripe/', views.stripe_webhook, name='stripe_webhook'),
    path('robots.txt', views.robots_txt, name='robots_txt'),
]
