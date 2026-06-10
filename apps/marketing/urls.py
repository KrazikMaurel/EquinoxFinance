from django.urls import path

from . import views

app_name = 'marketing'

urlpatterns = [
    path('', views.StudioView.as_view(), name='studio'),
    path('generar/', views.GenerateAssetView.as_view(), name='generate'),
    path('biblioteca/', views.AssetListView.as_view(), name='asset_list'),
    path('pieza/<int:pk>/', views.AssetDetailView.as_view(), name='asset_detail'),
    path('pieza/<int:pk>/regenerar/', views.RegenerateView.as_view(), name='regenerate'),
    path('pieza/<int:pk>/eliminar/', views.DeleteAssetView.as_view(), name='delete_asset'),

    # Live-events generator
    path('eventos/', views.EventStudioView.as_view(), name='event_studio'),
    path('eventos/generar/', views.GenerateEventKitView.as_view(), name='event_generate'),
    path('eventos/biblioteca/', views.EventKitListView.as_view(), name='event_list'),
    path('eventos/<int:pk>/', views.EventKitDetailView.as_view(), name='event_detail'),
    path('eventos/<int:pk>/invitacion-pdf/', views.EventBrochurePDFView.as_view(), name='event_pdf'),
    path('eventos/<int:pk>/eliminar/', views.DeleteEventKitView.as_view(), name='delete_event'),

    # Sales PDF generator
    path('ventas/', views.SalesStudioView.as_view(), name='sales_studio'),
    path('ventas/generar/', views.GenerateSalesSheetView.as_view(), name='sales_generate'),
    path('ventas/<int:pk>/', views.SalesSheetDetailView.as_view(), name='sales_detail'),
    path('ventas/<int:pk>/pdf/', views.SalesSheetPDFView.as_view(), name='sales_pdf'),
    path('ventas/<int:pk>/eliminar/', views.DeleteSalesSheetView.as_view(), name='delete_sales'),

    # Social-image generator (Nano Banana + branded composer)
    path('imagenes/', views.ImageStudioView.as_view(), name='image_studio'),
    path('imagenes/generar/', views.GenerateImageView.as_view(), name='image_generate'),
    path('imagenes/<int:pk>/', views.ImageDetailView.as_view(), name='image_detail'),
    path('imagenes/<int:pk>/descargar/', views.ImageDownloadView.as_view(), name='image_download'),
    path('imagenes/<int:pk>/eliminar/', views.DeleteImageView.as_view(), name='delete_image'),
]
