from django.contrib import admin
from django.contrib.auth.views import LogoutView
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path('login/', include('Login.urls')),
    path('logout/', LogoutView.as_view(template_name="logout.html"), name="logout"),
    path('yourenquete/', include('Create.urls', namespace='Create')),
    path('answerenquete/', include('Answer.urls')),
]
