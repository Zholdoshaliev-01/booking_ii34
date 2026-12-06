import os
import sys
from datetime import date, timedelta
from io import BytesIO
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'my_project.settings')

import django

django.setup()

from django.core.files.base import ContentFile
from PIL import Image, ImageDraw

from booking_app.models import (
    Booking,
    City,
    Country,
    Hotel,
    HotelImage,
    Review,
    Room,
    RoomImage,
    Service,
    UserProfile,
)


def make_image(filename: str, color: tuple[int, int, int], text: str) -> ContentFile:
    r = min(max(color[0], 0), 255)
    g = min(max(color[1], 0), 255)
    b = min(max(color[2], 0), 255)
    img = Image.new('RGB', (800, 500), color=(r, g, b))
    draw = ImageDraw.Draw(img)
    draw.rectangle([20, 20, 780, 480], outline=(255, 255, 255), width=3)
    draw.text((40, 40), text, fill=(255, 255, 255))
    buf = BytesIO()
    img.save(buf, format='JPEG', quality=85)
    return ContentFile(buf.getvalue(), name=filename)


def seed():
    # 1. Country (6 записей)
    countries_spec = [
        ('Кыргызстан', 'Kyrgyzstan', 'kyrgyzstan.jpg', (34, 87, 120)),
        ('Казахстан', 'Kazakhstan', 'kazakhstan.jpg', (28, 107, 114)),
        ('Узбекистан', 'Uzbekistan', 'uzbekistan.jpg', (42, 95, 135)),
        ('Грузия', 'Georgia', 'georgia.jpg', (120, 55, 65)),
        ('Турция', 'Turkey', 'turkey.jpg', (140, 50, 55)),
        ('Азербайджан', 'Azerbaijan', 'azerbaijan.jpg', (35, 105, 130)),
    ]
    countries = {}
    for name_ru, name_en, fname, color in countries_spec:
        obj, _ = Country.objects.get_or_create(
            country_name_ru=name_ru,
            defaults={
                'country_name_en': name_en,
                'country_image': make_image(fname, color, name_en),
            },
        )
        countries[name_en] = obj

    # 2. City (6 записей)
    cities_spec = [
        ('Бишкек', 'Bishkek', 'Kyrgyzstan', 'bishkek.jpg', (52, 78, 110)),
        ('Чолпон-Ата', 'Cholpon-Ata', 'Kyrgyzstan', 'cholpon_ata.jpg', (24, 110, 140)),
        ('Алматы', 'Almaty', 'Kazakhstan', 'almaty.jpg', (68, 92, 76)),
        ('Ташкент', 'Tashkent', 'Uzbekistan', 'tashkent.jpg', (55, 105, 115)),
        ('Тбилиси', 'Tbilisi', 'Georgia', 'tbilisi.jpg', (115, 75, 60)),
        ('Баку', 'Baku', 'Azerbaijan', 'baku.jpg', (45, 95, 125)),
    ]
    cities = {}
    for name_ru, name_en, c_key, fname, color in cities_spec:
        obj, _ = City.objects.get_or_create(
            city_name_ru=name_ru,
            country=countries[c_key],
            defaults={
                'city_name_en': name_en,
                'city_image': make_image(fname, color, name_en),
            },
        )
        cities[name_en] = obj

    # 3. UserProfile (6 записей: 3 owner, 3 client)
    users_spec = [
        ('bekzat_owner', 'Бекзат', 'Осмонов', 'bekzat@example.com', '+996555102030', 34, 'owner', 'Kyrgyzstan', 'bekzat.jpg', (70, 70, 95)),
        ('dana_owner', 'Дана', 'Нурланова', 'dana@example.com', '+77015554433', 29, 'owner', 'Kazakhstan', 'dana.jpg', (95, 65, 80)),
        ('nino_owner', 'Нино', 'Беридзе', 'nino@example.com', '+995555112233', 38, 'owner', 'Georgia', 'nino.jpg', (85, 60, 70)),
        ('aibek_client', 'Айбек', 'Токтосунов', 'aibek@example.com', '+996700112233', 26, 'client', 'Kyrgyzstan', 'aibek.jpg', (55, 95, 85)),
        ('alina_client', 'Алина', 'Ким', 'alina@example.com', '+77778889900', 31, 'client', 'Kazakhstan', 'alina.jpg', (105, 80, 60)),
        ('timur_client', 'Тимур', 'Каримов', 'timur@example.com', '+998901234567', 28, 'client', 'Uzbekistan', 'timur.jpg', (60, 85, 105)),
    ]
    users = {}
    for uname, fname_u, lname, email, phone, age, role, c_key, img_name, color in users_spec:
        user, created = UserProfile.objects.get_or_create(
            username=uname,
            defaults={
                'first_name': fname_u,
                'last_name': lname,
                'email': email,
                'phone_number': phone,
                'age': age,
                'role': role,
                'country': countries[c_key],
                'user_image': make_image(img_name, color, uname),
            },
        )
        if created:
            user.set_password('Pass12345!')
            user.save()
        users[uname] = user

    # 4. Service (6 записей)
    services_spec = [
        ('Wi-Fi', 'Wi-Fi', 'wifi.jpg', (45, 85, 130)),
        ('Парковка', 'Parking', 'parking.jpg', (75, 80, 85)),
        ('Завтрак', 'Breakfast', 'breakfast.jpg', (145, 100, 50)),
        ('Бассейн', 'Swimming Pool', 'pool.jpg', (30, 125, 150)),
        ('SPA', 'SPA', 'spa.jpg', (110, 75, 115)),
        ('Трансфер', 'Airport Transfer', 'transfer.jpg', (60, 95, 75)),
    ]
    services = {}
    for name_ru, name_en, fname, color in services_spec:
        obj, _ = Service.objects.get_or_create(
            service_name_ru=name_ru,
            defaults={
                'service_name_en': name_en,
                'service_image': make_image(fname, color, name_en),
            },
        )
        services[name_en] = obj

    # 5. Hotel (6 записей) + 6. HotelImage (по 3 фото на каждый отель = 18 фото)
    hotels_spec = [
        (
            'Orion Hotel Bishkek', 'Orion Hotel Bishkek', 'Bishkek', 'Kyrgyzstan', 5,
            'проспект Чынгыза Айтматова, 24', 720001,
            'Современный отель в центре Бишкека с рестораном, спа-зоной и видом на горы.',
            'Modern hotel in central Bishkek with a restaurant, spa area, and mountain views.',
            'bekzat_owner', 'orion', (40, 65, 95),
            ['Wi-Fi', 'Parking', 'Breakfast', 'SPA', 'Airport Transfer'],
        ),
        (
            'Issyk-Kul Resort & Spa', 'Issyk-Kul Resort & Spa', 'Cholpon-Ata', 'Kyrgyzstan', 4,
            'Советская улица, 112', 722420,
            'Курортный отель у озера Иссык-Куль с открытым бассейном и семейными номерами.',
            'Lakeside resort by Issyk-Kul with an outdoor pool and family rooms.',
            'bekzat_owner', 'issykkul', (25, 95, 125),
            ['Wi-Fi', 'Parking', 'Breakfast', 'Swimming Pool'],
        ),
        (
            'Tien Shan Grand Almaty', 'Tien Shan Grand Almaty', 'Almaty', 'Kazakhstan', 5,
            'проспект Достык, 89', 50010,
            'Отель в деловом центре Алматы с панорамными окнами и высоким уровнем сервиса.',
            'Business-district hotel in Almaty with panoramic windows and high service standards.',
            'dana_owner', 'tienshan', (55, 75, 65),
            ['Wi-Fi', 'Breakfast', 'Swimming Pool', 'SPA', 'Airport Transfer'],
        ),
        (
            'Registan Plaza Tashkent', 'Registan Plaza Tashkent', 'Tashkent', 'Uzbekistan', 4,
            'улица Амира Темура, 45', 100000,
            'Комфортабельный отель в центре Ташкента с восточным гостеприимством и фитнес-залом.',
            'Comfortable hotel in central Tashkent with warm hospitality and fitness facilities.',
            'dana_owner', 'registan', (65, 95, 110),
            ['Wi-Fi', 'Parking', 'Breakfast', 'Airport Transfer'],
        ),
        (
            'Mtatsminda Heritage Tbilisi', 'Mtatsminda Heritage Tbilisi', 'Tbilisi', 'Georgia', 5,
            'улица Шота Руставели, 18', 108,
            'Бутик-отель в историческом центре Тбилиси с винным погребом и террасой.',
            'Boutique hotel in historic Tbilisi with a wine cellar and terrace.',
            'nino_owner', 'mtatsminda', (105, 65, 55),
            ['Wi-Fi', 'Breakfast', 'SPA', 'Airport Transfer'],
        ),
        (
            'Caspian Breeze Baku', 'Caspian Breeze Baku', 'Baku', 'Azerbaijan', 4,
            'проспект Нефтяников, 64', 1000,
            'Отель у набережной Баку с видом на Каспийское море и современными залами.',
            'Hotel near Baku boulevard with Caspian Sea views and modern rooms.',
            'nino_owner', 'caspian', (45, 90, 120),
            ['Wi-Fi', 'Parking', 'Breakfast', 'Swimming Pool'],
        ),
    ]

    hotels = {}
    for h_ru, h_en, city_k, c_k, stars, street, postal, d_ru, d_en, owner_k, prefix, color, srv_keys in hotels_spec:
        hotel, _ = Hotel.objects.get_or_create(
            hotel_name_ru=h_ru,
            defaults={
                'hotel_name_en': h_en,
                'city': cities[city_k],
                'country': countries[c_k],
                'hotel_stars': stars,
                'street': street,
                'postal_index': postal,
                'description_ru': d_ru,
                'description_en': d_en,
                'owner': users[owner_k],
            },
        )
        hotel.service.set([services[k] for k in srv_keys])
        hotels[h_en] = hotel

        if not hotel.photo_hotel.exists():
            for idx in range(1, 4):
                shifted = (color[0] + idx * 12, color[1] + idx * 10, color[2] + idx * 8)
                HotelImage.objects.create(
                    hotel=hotel,
                    hotel_image=make_image(f'{prefix}_{idx}.jpg', shifted, f'{h_en} #{idx}'),
                )

    # 7. Room (12 записей — по 2 на отель; hotel_number имеет unique=True) + 8. RoomImage (по 2 фото)
    rooms_spec = [
        ('Orion Hotel Bishkek', 101, 'люкс', 'свободный', 14000, 'Просторный люкс с гостиной и рабочим столом.', 'Spacious suite with lounge and desk.', 2),
        ('Orion Hotel Bishkek', 102, 'двухместный', 'забронированный', 8500, 'Уютный двухместный номер с видом на город.', 'Cozy double room with city view.', 2),
        ('Issyk-Kul Resort & Spa', 201, 'семейный', 'свободный', 11000, 'Семейный номер с двумя спальнями у пляжа.', 'Family room with two bedrooms near beach.', 4),
        ('Issyk-Kul Resort & Spa', 202, 'полулюкс', 'занят', 7800, 'Светлый полулюкс с балконом.', 'Bright junior suite with balcony.', 2),
        ('Tien Shan Grand Almaty', 301, 'люкс', 'свободный', 18500, 'Люкс на верхнем этаже с видом на горы.', 'Top-floor suite with mountain view.', 2),
        ('Tien Shan Grand Almaty', 302, 'эконом', 'свободный', 5200, 'Компактный номер для деловых поездок.', 'Compact room for business trips.', 1),
        ('Registan Plaza Tashkent', 401, 'двухместный', 'свободный', 6900, 'Светлый двухместный номер с кондиционером.', 'Bright double room with air conditioning.', 2),
        ('Registan Plaza Tashkent', 402, 'семейный', 'забронированный', 10200, 'Просторный семейный номер для поездки с детьми.', 'Spacious family room for trips with kids.', 4),
        ('Mtatsminda Heritage Tbilisi', 501, 'люкс', 'свободный', 15500, 'Люкс с балконом и видом на старый город.', 'Suite with balcony overlooking old town.', 2),
        ('Mtatsminda Heritage Tbilisi', 502, 'одноместный', 'свободный', 6400, 'Тихий одноместный номер с удобной кроватью.', 'Quiet single room with comfortable bed.', 1),
        ('Caspian Breeze Baku', 601, 'полулюкс', 'свободный', 12400, 'Полулюкс в современном стиле с зоной отдыха.', 'Modern junior suite with sitting area.', 2),
        ('Caspian Breeze Baku', 602, 'эконом', 'занят', 5800, 'Практичный номер рядом с центром.', 'Practical room near the city center.', 1),
    ]
    rooms = {}
    for h_key, num, r_type, status, price, d_ru, d_en, guests in rooms_spec:
        room, _ = Room.objects.get_or_create(
            hotel_number=num,
            defaults={
                'hotel': hotels[h_key],
                'room_type': r_type,
                'room_status': status,
                'price': price,
                'room_description_ru': d_ru,
                'room_description_en': d_en,
                'max_guest': guests,
            },
        )
        rooms[num] = room
        if not room.room_image.exists():
            for idx in range(1, 3):
                RoomImage.objects.create(
                    room=room,
                    room_photo=make_image(f'room_{num}_{idx}.jpg', (90 + idx * 12, 80 + idx * 8, 70), f'Room {num} #{idx}'),
                )

    # 9. Booking (6 записей)
    today = date.today()
    bookings_spec = [
        ('Orion Hotel Bishkek', 102, 'aibek_client', 2, 5),
        ('Issyk-Kul Resort & Spa', 202, 'aibek_client', 4, 8),
        ('Tien Shan Grand Almaty', 301, 'alina_client', 6, 9),
        ('Registan Plaza Tashkent', 402, 'timur_client', 1, 4),
        ('Mtatsminda Heritage Tbilisi', 501, 'alina_client', 10, 13),
        ('Caspian Breeze Baku', 602, 'timur_client', 0, 3),
    ]
    for h_key, room_num, client_k, d_in, d_out in bookings_spec:
        Booking.objects.get_or_create(
            hotel=hotels[h_key],
            room=rooms[room_num],
            user=users[client_k],
            check_in=today + timedelta(days=d_in),
            check_out=today + timedelta(days=d_out),
        )

    # 10. Review (12 записей — по 2 на каждый отель)
    reviews_spec = [
        ('Orion Hotel Bishkek', 'aibek_client', 'Отличный отель, тихо, чистые номера и вкусные завтраки.', 9),
        ('Orion Hotel Bishkek', 'alina_client', 'Удобное расположение и вежливый персонал на ресепшене.', 10),
        ('Issyk-Kul Resort & Spa', 'aibek_client', 'Хорошее расположение у озера, бассейн чистый.', 8),
        ('Issyk-Kul Resort & Spa', 'timur_client', 'Отлично подошло для семейного отдыха на выходных.', 9),
        ('Tien Shan Grand Almaty', 'alina_client', 'Прекрасный вид из окна и быстрый Wi-Fi.', 10),
        ('Tien Shan Grand Almaty', 'aibek_client', 'Высокий уровень сервиса, всё на месте для работы.', 9),
        ('Registan Plaza Tashkent', 'timur_client', 'Очень уютно, сытные завтраки и быстрое заселение.', 9),
        ('Registan Plaza Tashkent', 'alina_client', 'Чистые номера и удобный трансфер из аэропорта.', 8),
        ('Mtatsminda Heritage Tbilisi', 'alina_client', 'Атмосферный отель в центре, приятно посидеть на террасе.', 10),
        ('Mtatsminda Heritage Tbilisi', 'timur_client', 'Отличный сервис и тишина по ночам.', 9),
        ('Caspian Breeze Baku', 'timur_client', 'Рядом с набережной и кафе, легко добираться куда угодно.', 8),
        ('Caspian Breeze Baku', 'aibek_client', 'Хорошее соотношение цены и качества для Баку.', 8),
    ]
    for h_key, client_k, text, rating in reviews_spec:
        Review.objects.get_or_create(
            hotel=hotels[h_key],
            user=users[client_k],
            defaults={
                'text': text,
                'ratting': rating,
            },
        )

    print('Все данные для моделей booking_app успешно добавлены.')


if __name__ == '__main__':
    seed()