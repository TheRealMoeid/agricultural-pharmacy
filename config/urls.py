"""Top-level URL routing.

Each app's URLs get included here as the apps are added. The admin lives on a
configurable path (DJANGO_ADMIN_URL) so it is not at the default /admin/ in
production.
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.templatetags.static import static as static_url
from django.urls import include, path
from django.views import defaults as error_views
from django.views.generic import RedirectView

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    # Browsers and crawlers ask for /favicon.ico on their own. Send them to the
    # tab icon instead of drawing the 404 page for each of them (D51). A plain
    # redirect, not a permanent one: browsers keep those forever, and the icon
    # file may get a new name one day.
    path("favicon.ico", RedirectView.as_view(url=static_url("img/favicon-32.png"), permanent=False)),
    path("click/", include("apps.core.urls")),
    path("products/", include("apps.catalog.urls")),
    path("consultation/", include("apps.consultations.urls")),
    path("articles/", include("apps.articles.urls")),
    path("staff/", include("apps.staff_panel.urls")),
    path("", include("apps.pages.urls")),
]

# No handler404 or handler500 here on purpose (D49): Django looks for
# templates/404.html and templates/500.html by itself when DEBUG is off.

if settings.DEBUG:
    # In production Nginx serves the media files.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    # Look at the two error pages without turning DEBUG off. With DEBUG on,
    # Django would show its own technical pages instead of ours.
    urlpatterns += [
        path("__errors__/404/", error_views.page_not_found, {"exception": Exception("preview")}),
        path("__errors__/500/", error_views.server_error),
    ]
