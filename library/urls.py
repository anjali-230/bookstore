from django.urls import path
from . import views

urlpatterns = [
    path('' ,views.book_list, name='book_list'),
    path('add/',views.add_book, name='add_book'),
    path('delete/<int:id>/',views.delete_book, name='delete_book'),
    path('update/<int:id>/',views.update_book, name='update_book'),
    path('signup',views.signup , name='signup'),
    path('issue_book/', views.issue_book, name='issue_book'),
    path('my_books/', views.my_books, name='my_books'),
    path('return/<int:id>/', views.return_book, name='return_book'),
    path('logout/',views.logout_view,name='logout'),
]