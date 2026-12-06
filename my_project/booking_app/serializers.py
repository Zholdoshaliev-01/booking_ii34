from rest_framework import serializers
from .models import Country, City, Service, UserProfile,Hotel, HotelImage, Room, RoomImage,Booking, Review
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate


class UserRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ('username', 'email', 'password', 'phone_number')
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = UserProfile.objects.create_user(**validated_data)
        return user

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {
            'user': {
                'username': instance.username,
                'email': instance.email,
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        user = authenticate(**data)
        if user and user.is_active:
            return user
        raise serializers.ValidationError("Неверные учетные данные")

    def to_representation(self, instance):
        refresh = RefreshToken.for_user(instance)
        return {
            'user': {
                'username': instance.username,
                'email': instance.email,
            },
            'access': str(refresh.access_token),
            'refresh': str(refresh),
        }


class CountrySerializers(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ['country_name']

class CountryNameSerializers(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ['country_name', 'country_image']


class UserProfileListSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'first_name', 'last_name', 'role']


class UserProfileDetailSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'


class UserProfileReviewSerializers(serializers.ModelSerializer):
    country = CountryNameSerializers()
    class Meta:
        model = UserProfile
        fields = ['username', 'user_image', 'country']


class UserProfileNameSerializers(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['first_name', 'last_name']


class CityListSerializers(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['id', 'city_name', 'city_image']

class CityNameSerializers(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = ['city_name']


class ServiceNameSerializers(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ['service_name', 'service_image']

class ServiceSerializers(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = '__all__'


class HotelImageSerializers(serializers.ModelSerializer):
    class Meta:
        model = HotelImage
        fields = ['hotel_image']


class HotelSerializers(serializers.ModelSerializer):
    class Meta:
        model = Hotel
        fields = '__all__'


class HotelListSerializers(serializers.ModelSerializer):
    city = CityNameSerializers()
    country = CountrySerializers()
    photo_hotel = HotelImageSerializers(read_only=True, many=True)
    avg_rating = serializers.SerializerMethodField()
    count_review = serializers.SerializerMethodField()
    class Meta:
        model = Hotel
        fields = ['id', 'photo_hotel', 'hotel_name', 'city', 'country', 'hotel_stars', 'street', 'avg_rating', 'count_review']

    def get_avg_rating(self, obj):
        return obj.get_avg_rating()

    def get_count_review(self, obj):
        return obj.get_count_review()


class CityDetailSerializers(serializers.ModelSerializer):
    city_hotels = HotelListSerializers(many=True, read_only=True)
    class Meta:
        model = City
        fields = ['city_name', 'city_hotels']


class RoomListSerializers(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ['id', 'room_type', 'hotel_number', 'room_status', 'price', 'max_guest', 'room_description']


class RoomImageSerializers(serializers.ModelSerializer):
    class Meta:
        model = RoomImage
        fields = ['room_photo']


class RoomSerializers(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = "__all__"


class RoomDetailSerializers(serializers.ModelSerializer):
    room_image = RoomImageSerializers(read_only=True, many=True)
    class Meta:
        model = Room
        fields = ['room_type', 'hotel_number', 'room_description', 'room_image']


class BookingSerializers(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = '__all__'


class ReviewSerializers(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'


class ReviewListSerializers(serializers.ModelSerializer):
    user = UserProfileReviewSerializers()
    class Meta:
        model = Review
        fields = ['id', 'user', 'text']


class ReviewDetailSerializers(serializers.ModelSerializer):
    user = UserProfileReviewSerializers()
    created_date = serializers.DateTimeField(format='%Y-%M-%d')
    class Meta:
        model = Review
        fields = ['user', 'text', 'ratting', 'created_date']


class HotelDetailSerializers(serializers.ModelSerializer):
    city = CityNameSerializers()
    country = CountrySerializers()
    photo_hotel = HotelImageSerializers(read_only=True, many=True)
    service = ServiceNameSerializers(many=True)
    owner = UserProfileNameSerializers()
    room_hotels = RoomListSerializers(many=True, read_only=True)
    review_hotels = ReviewListSerializers(read_only=True, many=True)
    avg_rating = serializers.SerializerMethodField()
    count_review = serializers.SerializerMethodField()

    class Meta:
        model = Hotel
        fields = ['photo_hotel', 'hotel_stars', 'hotel_name', 'city', 'country', 'postal_index', 'street',
                  'avg_rating', 'count_review', 'service', 'description', 'owner', 'room_hotels', 'review_hotels']

    def get_avg_rating(self, obj):
        return obj.get_avg_rating()

    def get_count_review(self, obj):
        return obj.get_count_review()

