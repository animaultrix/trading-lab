from django.urls import path

from .views import FakeBacktestView

urlpatterns = [
    path('fake/', FakeBacktestView.as_view(), name='fake-backtest'),
]
