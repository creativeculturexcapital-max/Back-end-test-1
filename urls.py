from django.contrib import admin
from django.urls import path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
@api_view(["GET"])
@permission_classes([IsAdminUser])
def health(request):
    return Response({"status": "ok", "service": "CCxC API", "version": "v1"})
urlpatterns = [path("admin/", admin.site.urls), path("api/v1/health/", health)]
