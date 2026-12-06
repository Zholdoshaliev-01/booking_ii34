from rest_framework import routers
from .views import (RoomEditViewAPIView, RoomCreteViewAPIView, CityDerailAPIView, CityListAPIView, ServiceViewSet, HotelListViewAPIView,
                    HotelEditViewAPIView, ReviewCreateAPIView, UserProfileDetailView, UserProfileListView,
                    RoomListAPIView, RoomDetailAPIView, ReviewUpdateAPIView, BookingViewSet, ReviewListAPIView, ReviewDetailAPIView,
                    HotelDetailViewAPIView, HotelCreteViewAPIView, RegisterView, LoginView, LogoutView)
from django.urls import path, include


router = routers.SimpleRouter()
router.register(r'booking', BookingViewSet)

urlpatterns = [
    path('', include(router.urls)),

    path('register/', RegisterView.as_view(), name='user_register'),
    path('login/', LoginView.as_view(), name='user_login'),
    path('logout/', LogoutView.as_view(), name='user_logout'),

    path('cities/', CityListAPIView.as_view(), name='city_list'),
    path('cities/<int:pk>/', CityDerailAPIView.as_view(), name='city_detail'),
    path('hotels/', HotelListViewAPIView.as_view(), name='hotel_list'),
    path('hotels/<int:pk>/', HotelDetailViewAPIView.as_view(), name='hotel_detail'),
    path('room/', RoomListAPIView.as_view(), name='room_list'),
    path('room/<int:pk>/', RoomDetailAPIView.as_view(), name='room_detail'),
    path('review/', ReviewListAPIView.as_view(), name='review_list'),
    path('review/<int:pk>/', ReviewDetailAPIView.as_view(), name='review_detail'),
    path('review/create/', ReviewCreateAPIView.as_view(), name='review_create'),
    path('review/<int:pk>/update/', ReviewUpdateAPIView.as_view(), name='review_update'),
    path('user/', UserProfileListView.as_view(), name='user_list'),
    path('user/<int:pk>/', UserProfileDetailView.as_view(), name='user_detail'),

    path('hotels/create/', HotelCreteViewAPIView.as_view(), name='hotel_create'),
    path('hotels/<int:pk>/edit/', HotelEditViewAPIView.as_view(), name='hotel_edit'),
    path('room/create/', RoomCreteViewAPIView.as_view(), name='oom_create'),
    path('room/<int:pk>/edit/', RoomEditViewAPIView.as_view(), name='room_edit'),

]