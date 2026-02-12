import json
import stripe
import os
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.conf import settings
from .models import NameReport
from .ai_analysis import analyze_business_name


def home(request):
    return render(request, 'home.html', {
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    })


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Allow: /",
        "Sitemap: https://nameguard.tinyship.ai/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def scan_name(request):
    if request.method != 'POST':
        return redirect('home')

    business_name = request.POST.get('business_name', '').strip()
    if not business_name:
        return redirect('home')

    # Create report placeholder
    report = NameReport.objects.create(business_name=business_name)

    # Staff bypass - skip payment
    if request.user.is_authenticated and request.user.is_staff:
        return _process_report(request, report)

    # Create Stripe checkout session
    stripe.api_key = settings.STRIPE_SECRET_KEY
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': f'NameGuard AI Report: {business_name}',
                        'description': 'Comprehensive business name risk analysis',
                    },
                    'unit_amount': 900,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri(f'/report/{report.id}/process/'),
            cancel_url=request.build_absolute_uri('/'),
            metadata={'report_id': str(report.id)},
        )
        report.stripe_session_id = checkout_session.id
        report.save()
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        report.delete()
        return render(request, 'home.html', {
            'error': f'Payment error: {str(e)}',
            'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
        })


def process_report(request, report_id):
    report = get_object_or_404(NameReport, id=report_id)

    # Staff bypass
    if request.user.is_authenticated and request.user.is_staff:
        if not report.paid:
            return _process_report(request, report)
        return redirect('view_report', report_id=report.id)

    # Verify payment
    if not report.paid and report.stripe_session_id:
        stripe.api_key = settings.STRIPE_SECRET_KEY
        try:
            session = stripe.checkout.Session.retrieve(report.stripe_session_id)
            if session.payment_status == 'paid':
                report.paid = True
                report.save()
            else:
                return redirect('home')
        except Exception:
            return redirect('home')

    if not report.paid:
        return redirect('home')

    if not report.raw_analysis:
        return _process_report(request, report)

    return redirect('view_report', report_id=report.id)


def _process_report(request, report):
    try:
        analysis = analyze_business_name(report.business_name)
        report.brand_risk_score = analysis.get('brand_risk_score', 50)
        report.trademark_risk = analysis.get('trademark_risk', {})
        report.domain_availability = analysis.get('domain_availability', {})
        report.social_handles = analysis.get('social_handles', {})
        report.seo_collision = analysis.get('seo_collision', {})
        report.summary = analysis.get('summary', '')
        report.raw_analysis = analysis
        report.paid = True
        report.save()
        return redirect('view_report', report_id=report.id)
    except Exception as e:
        return render(request, 'home.html', {
            'error': f'Analysis error: {str(e)}',
            'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
        })


def view_report(request, report_id):
    report = get_object_or_404(NameReport, id=report_id)
    if not report.paid and not (request.user.is_authenticated and request.user.is_staff):
        return redirect('home')
    return render(request, 'report.html', {'report': report})


@csrf_exempt
@require_POST
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
        if settings.STRIPE_WEBHOOK_SECRET:
            event = stripe.Webhook.construct_event(payload, sig_header, settings.STRIPE_WEBHOOK_SECRET)
        else:
            event = json.loads(payload)
    except Exception:
        return HttpResponse(status=400)

    if event.get('type') == 'checkout.session.completed':
        session = event['data']['object']
        report_id = session.get('metadata', {}).get('report_id')
        if report_id:
            try:
                report = NameReport.objects.get(id=int(report_id))
                report.paid = True
                report.save()
            except NameReport.DoesNotExist:
                pass

    return HttpResponse(status=200)
