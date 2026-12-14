from django.core.management.base import BaseCommand

from core.models import Category, FoodItem


class Command(BaseCommand):
    help = 'Seed the database with a demo food menu'

    def handle(self, *args, **options):
        menu = {
            'Pizza': [
                ('Truffle Margherita', 'San Marzano tomato, mozzarella, basil and truffle oil', '349.00', True, 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?auto=format&fit=crop&w=900&q=85'),
                ('Hot Honey Pepperoni', 'Pepperoni, chili honey, mozzarella and parmesan', '399.00', True, 'https://images.unsplash.com/photo-1628840042765-356cda07504e?auto=format&fit=crop&w=900&q=85'),
                ('Garden Special', 'Roasted peppers, mushrooms, olives and fresh basil', '299.00', False, 'https://images.unsplash.com/photo-1579751626657-72bc17010498?auto=format&fit=crop&w=900&q=85'),
            ],
            'Burgers': [
                ('Classic Smash', 'Double beef, American cheese, pickles and crave sauce', '279.00', True, 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=900&q=85'),
                ('Crispy Chicken', 'Buttermilk chicken, slaw, pickles and hot mayo', '259.00', True, 'https://images.unsplash.com/photo-1615297928064-24977384d0da?auto=format&fit=crop&w=900&q=85'),
            ],
            'Bowls': [
                ('Green Goddess', 'Avocado, greens, quinoa, cucumber and herb dressing', '249.00', False, 'https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=900&q=85'),
                ('Teriyaki Chicken', 'Chicken, rice, edamame, sesame and teriyaki glaze', '299.00', True, 'https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=900&q=85'),
            ],
            'Pasta': [
                ('Creamy Vodka Rigatoni', 'Tomato cream, pecorino and fresh basil', '319.00', True, 'https://images.unsplash.com/photo-1473093295043-cdd812d0e601?auto=format&fit=crop&w=900&q=85'),
                ('Pesto Trofie', 'Basil pesto, parmesan, pine nuts and greens', '299.00', False, 'https://images.unsplash.com/photo-1555949258-eb67b1ef0ceb?auto=format&fit=crop&w=900&q=85'),
            ],
            'Desserts': [
                ('Chocolate Tiramisu', 'Espresso-soaked sponge, mascarpone and cocoa', '179.00', True, 'https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?auto=format&fit=crop&w=900&q=85'),
            ],
        }
        created = 0
        for category_name, items in menu.items():
            slug = category_name.lower().replace(' ', '-')
            category, _ = Category.objects.get_or_create(slug=slug, defaults={'name': category_name})
            for name, description, price, featured, image_url in items:
                _, was_created = FoodItem.objects.update_or_create(
                    name=name,
                    defaults={
                        'category': category,
                        'description': description,
                        'price': price,
                        'is_featured': featured,
                        'is_available': True,
                        'image_url': image_url,
                    },
                )
                created += int(was_created)
        self.stdout.write(self.style.SUCCESS(f'Seeded menu data ({created} new dishes).'))
