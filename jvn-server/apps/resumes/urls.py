from django.urls import path
from . import views
urlpatterns = [
    path('cv/upload-signature/', views.CVUploadSignatureView.as_view(), name='cv-upload-signature'),
    path('cv/', views.CVManageView.as_view(), name='cvs'),
    path('cv/<int:cv_id>/',views.CVDetailView.as_view(),name='cv-detail'),
    path('cv/<int:cv_id>/set-default/',views.CVSetDefaultView.as_view(),name = 'set-default'),
    path('cv/<int:cv_id>/update',views.CVUpdateView.as_view(),name='cv-update'),
    path('cv/<int:cv_id>/public',views.CVPublicView.as_view(),name='public'),
    path('tags/', views.TagListView.as_view(),name = 'tag-list'),
]