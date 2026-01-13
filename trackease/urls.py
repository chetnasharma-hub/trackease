from django.urls import path
from . import views

urlpatterns = [
    path('', views.intro, name='intro'),
    path('courier/<int:pk>/', views.courier_detail, name='courier_detail'),
    # add create/edit URL names referenced in template:
    path('courier/create/', views.courier_create, name='courier_create'),

    path('home/', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login, name='login'),
    path('logincreate/', views.logincreate, name='logincreate'),
    path('logout/',views.logout,name ="logout"),
    path("tracking/", views.tracking, name="tracking"),
    # path("check_price/", views.check_price, name="check_price"),
    path("tracking_result/<str:ref_id>/", views.tracking_result, name="tracking_result"),
    path('profile/', views.profile, name='profile'),
    path("reset_password/", views.reset_password, name="reset_password"),
    path("send-details/<str:ref_id>/",views.send_details,name="send_details"),

]
