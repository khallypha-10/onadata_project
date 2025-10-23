from django.urls import path
from .views import HomePageView, OnadataFormView, OnadataFormJSONView, DiscoverFormsView

urlpatterns = [
    path('', HomePageView.as_view(), name='home'),
    path('form/<int:form_id>/', OnadataFormView.as_view(), name='form_detail'),
    path('form/<int:form_id>/json/', OnadataFormJSONView.as_view(), name='form_json'),
    path('discover-forms/', DiscoverFormsView.as_view(), name='discover_forms'),
]
