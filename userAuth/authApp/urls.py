from django.urls import path
from authApp.views import *


urlpatterns = [
    path('', loginPage, name='loginPage'),
    path('registerPage/', registerPage, name='registerPage'),
    path('logoutPage/', logoutPage, name='logoutPage'),
    path('changePassword/', changePassword, name='changePassword'),

    path('profile/', profile, name='profile'),
    path('updateProfile/', updateProfile, name='updateProfile'),
    
    path('home/', home, name='home'),
]