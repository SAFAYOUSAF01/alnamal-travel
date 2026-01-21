from django.urls import path, include, re_path
from rest_framework import routers
from travel_api.views import DestinationViewSet, register_user
from django.views.generic import TemplateView
from django.views.decorators.cache import never_cache

# ✅ Import custom admin site
from travel_api.admin import custom_admin_site

router = routers.DefaultRouter()
router.register(r'destinations', DestinationViewSet)

index_view = never_cache(TemplateView.as_view(template_name="index.html"))

urlpatterns = [
    path('admin/', custom_admin_site.urls), 
    path('api/', include(router.urls)),
    path('api/register/', register_user, name='register_user'),

    path('', include('travel_api.urls')),  

    # ⚠️ This should always be LAST
    re_path(r"^(?!admin).*", index_view),
]
