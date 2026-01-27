from django.urls import path 
from . import views
from .views import export_users, import_users


urlpatterns = [
    path('register/',views.register_view,name='register'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),
    path('dashboard/',views.dashboard_view,name='dashboard'),
    path('charts/',views.charts_view,name='charts'),
    path('edit-profile/',views.edit_profile,name='edit_profile'),
    path('delete-account/', views.delete_account, name='delete_account'),
    path('change-password/', views.change_password, name='change_password'),
    path('users/<int:user_id>/view/', views.user_view, name='user_view'),
    path('users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:user_id>/delete/', views.user_delete, name='user_delete'),
    path('users/<int:user_id>/change-password/', views.user_change_password, name='user_change_password'),
    path('users/export/', export_users, name='export_users'),
    path('users/import/', import_users, name='import_users'),
    
    # Forget Password & Reset Password URLs
    path('forget-password/', views.forget_password, name='forget_password'),
    path('validate-forget-password-email/', views.validate_forget_password_email, name='validate_forget_password_email'),
    path('reset-password/<str:token>/', views.reset_password, name='reset_password'),
    path('validate-reset-password/', views.validate_reset_password, name='validate_reset_password'),
]