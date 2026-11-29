from django.urls import path

from . import views

app_name = "staff_panel"

urlpatterns = [
    path("stock/", views.stock, name="stock"),
    path("stock/<int:pk>/availability/", views.set_availability, name="set_availability"),
]
