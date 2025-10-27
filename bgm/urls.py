"""bgm URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from rest_framework import routers

from indexes.api.views import IndexViewSet
from subjects.api.views import SubjectViewSet
from tags.api.views import TagViewSet
from django.views.generic import TemplateView
from django.conf.urls.static import static
from oauth.api.views import oauth_callback, test_authentication, test_token_access
from usercollections.api.views import sync_collections

router = routers.DefaultRouter()
router.register(r'api/indexes', IndexViewSet, basename='indexes')
router.register(r'api/tags', TagViewSet, basename='tags')
router.register(r'api/subjects', SubjectViewSet, basename='subjects')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(router.urls)),
    # path('', TemplateView.as_view(template_name='index.html')),
    # re_path('^(anime|book|music|game|real)/tag.*$', TemplateView.as_view(template_name='index.html'), name='tag'),
    # overwrite / to a template page rather than api root
    # re_path('^$', TemplateView.as_view(template_name='index.html')),
    # set api root to a dedicated url
    re_path('^api-root/', router.get_api_root_view()),
    # path('footer/', TemplateView.as_view(template_name='index.html')),
    # path('dialogue/', TemplateView.as_view(template_name='index.html')),
    # path('movie/', TemplateView.as_view(template_name='index.html')),
    # path('help/', TemplateView.as_view(template_name='index.html')),
    # path('about/', TemplateView.as_view(template_name='index.html')),
    # path('', include(router.urls)),
    path('api/oauth/callback/', oauth_callback, name='oauth_callback'),
    # Test endpoints
    path('api/test/auth/', test_authentication, name='test_authentication'),
    path('api/test/token/', test_token_access, name='test_token_access'),
    path('api/usercollections/sync/', sync_collections, name='sync_collections'),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
