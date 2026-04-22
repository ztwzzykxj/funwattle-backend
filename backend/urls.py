from django.http import JsonResponse
from django.urls import path, include

urlpatterns = [
    path('', lambda request: JsonResponse({'message': 'Backend is running'})),
    path('api/', include('controller.urls')),
]
