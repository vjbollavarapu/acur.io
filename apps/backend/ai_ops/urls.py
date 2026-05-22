from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AIModelViewSet, AIFeedbackViewSet, AIModelPerformanceViewSet

router = DefaultRouter()
router.register(r'models', AIModelViewSet)
router.register(r'feedback', AIFeedbackViewSet)
router.register(r'performance', AIModelPerformanceViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
