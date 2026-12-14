from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from .models import Category, FoodItem, Order


class FoodDeliveryTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name='Pizza', slug='pizza')
        self.item = FoodItem.objects.create(
            category=category,
            name='Margherita',
            description='Classic tomato and mozzarella',
            price='12.50',
            is_featured=True,
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Big cravings')

    def test_add_to_cart_and_update_session(self):
        response = self.client.post(reverse('add_to_cart', args=[self.item.id]), {'next': reverse('menu')})
        self.assertRedirects(response, reverse('menu'))
        self.assertEqual(self.client.session['cart'][str(self.item.id)], 1)

        response = self.client.post(reverse('update_cart', args=[self.item.id]), {'quantity': 3})
        self.assertRedirects(response, reverse('cart'))
        self.assertEqual(self.client.session['cart'][str(self.item.id)], 3)

    def test_order_displays_delivery_estimate(self):
        user = User.objects.create_user(username='customer', password='test-password')
        order = Order.objects.create(
            user=user,
            customer_name='Test Customer',
            phone='555-0100',
            address='1 Food Street',
            total='12.50',
        )
        self.assertEqual(order.delivery_estimate, '30–45 minutes')
