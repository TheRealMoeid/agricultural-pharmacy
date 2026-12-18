"""The public consultation forms and the notification that follows a submission."""
import logging

from django.shortcuts import redirect, render
from django.urls import reverse

from apps.catalog.models import Product

from .forms import ConsultationForm
from .models import ConsultationRequest
from .notifications import CRASHED, NotificationOutcome, send_consultation_notification
from .ratelimit import over_limit

logger = logging.getLogger(__name__)

Kind = ConsultationRequest.Kind


def _kind(request) -> str:
    """Which form: `?kind=farm_visit`, otherwise the question form. Always from the address."""
    wanted = request.GET.get("kind")
    return wanted if wanted in Kind.values else Kind.QUESTION


def _product_from_query(request):
    """Resolve a public product ID without trusting any posted form value."""
    raw_id = request.GET.get("product", "").strip()
    if not raw_id:
        return None
    try:
        product_id = int(raw_id)
    except (TypeError, ValueError):
        return None
    if product_id < 1:
        return None
    return Product.objects.select_related("product_type").filter(pk=product_id).first()


def _notify(consultation) -> None:
    """Tell the store about the saved request and store what happened."""
    try:
        outcome = send_consultation_notification(consultation)
    except Exception:  # noqa: BLE001 - a bug here must not cost the customer their page
        logger.exception("The notifier itself broke on request %s", consultation.pk)
        outcome = NotificationOutcome(ConsultationRequest.NotificationStatus.FAILED, CRASHED)
    consultation.notification_status = outcome.status
    consultation.notification_detail = outcome.detail
    # One extra UPDATE, of these two fields only: nothing else is re-saved.
    consultation.save(update_fields=["notification_status", "notification_detail"])


def consultation(request):
    kind = _kind(request)
    selected_product = _product_from_query(request) if kind == Kind.QUESTION else None
    product_not_found = kind == Kind.QUESTION and bool(request.GET.get("product")) and selected_product is None
    limited = False

    if request.method == "POST":
        if request.POST.get("website"):
            # A person never sees this field. Answer as if it worked, so the
            # bot learns nothing, and store nothing.
            return redirect("consultations:thank_you")
        if over_limit(request):
            limited = True
            form = ConsultationForm(kind=kind, product=selected_product, initial=request.POST.dict())
        else:
            form = ConsultationForm(request.POST, kind=kind, product=selected_product)
            if form.is_valid():
                saved = form.save()
                _notify(saved)
                if saved.product_id:
                    return redirect(f"{reverse('consultations:thank_you')}?product={saved.product_id}")
                return redirect("consultations:thank_you")
    else:
        form = ConsultationForm(kind=kind, product=selected_product)

    return render(
        request,
        "consultations/form.html",
        {
            "form": form,
            "kind": kind,
            "limited": limited,
            "Kind": Kind,
            "selected_product": selected_product,
            "product_not_found": product_not_found,
        },
        status=429 if limited else 200,
    )


def thank_you(request):
    return render(request, "consultations/thank_you.html", {"product": _product_from_query(request)})
