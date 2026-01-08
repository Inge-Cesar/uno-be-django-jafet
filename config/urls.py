from django.urls import path
from django.views.decorators.csrf import csrf_exempt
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
