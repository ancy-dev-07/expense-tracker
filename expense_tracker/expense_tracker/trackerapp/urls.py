from django.urls import path
from . import views

urlpatterns = [
    path('home', views.home, name="home"),
    path('signup/', views.signup_view, name="signup"),
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),
     path('', views.transaction_list, name="transaction_list"),
    path("transactions/", views.transaction_list, name="transaction_list"),
    path("transactions/add/", views.add_transaction, name="add_transaction"),
    path("transaction/edit/<int:pk>/", views.edit_transaction, name="edit_transaction"),
    path("transactions/delete/<int:pk>/", views.delete_transaction, name="delete_transaction"),
    path('budgets/add/', views.add_budget, name='add_budget'),
    path('budgets/<int:pk>/edit/', views.edit_budget, name='edit_budget'),
    path('budgets/<int:pk>/delete/', views.delete_budget, name='delete_budget'),
]
