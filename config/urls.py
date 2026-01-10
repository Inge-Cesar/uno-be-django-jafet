from django.urls import path, re_path
from django.views.decorators.csrf import csrf_exempt
from django.views.generic import TemplateView
from django.conf import settings
from django.conf.urls.static import static

# 👇 ESTA es la vista que procesa multipart/form-data para Upload
from graphene_file_upload.django import FileUploadGraphQLView

urlpatterns = [
    path(
        "graphql/",
        csrf_exempt(
            FileUploadGraphQLView.as_view(graphiql=True)
        ),
    ),
]

# Servir archivos multimedia en modo de desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# Catch-all para SPA (React)
# Esto debe ir AL FINAL para que no interfiera con graphql/ o media/
urlpatterns += [
    re_path(r'^.*$', TemplateView.as_view(template_name='index.html')),
]
