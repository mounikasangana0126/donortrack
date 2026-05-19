from django.urls import path
from . import views

urlpatterns = [
    # public
    path('',                                        views.home,                    name='home'),
    path('campaign/<uuid:pk>/',                     views.campaign_detail,         name='campaign_detail'),
    path('campaign/<uuid:pk>/donate/',              views.donate,                  name='donate'),
    path('campaign/<uuid:pk>/progress/',            views.progress_partial,        name='progress_partial'),
    path('campaign/<uuid:pk>/feed/',               views.feed_partial,            name='feed_partial'),
    # dashboard
    path('dashboard/',                              views.dashboard,               name='dashboard'),
    path('dashboard/campaign/new/',                 views.campaign_create,         name='campaign_create'),
    path('dashboard/campaign/<uuid:pk>/edit/',      views.campaign_edit,           name='campaign_edit'),
    path('dashboard/campaign/<uuid:pk>/toggle/',    views.campaign_toggle_status,  name='campaign_toggle'),
    path('dashboard/campaign/<uuid:pk>/donations/', views.campaign_donations,      name='campaign_donations'),
]
