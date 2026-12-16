"""Populate the database with demo data.

Every customer, order, address and phone number this command creates is
invented. Run it on a fresh database:

    python manage.py migrate
    python manage.py seed_demo

It is safe to run again: it clears the demo tables first.
"""
import os
from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from shop.demo_data import BRANDS, PRODUCTS
from shop.models import (
    Bill,
    BillItem,
    Brand,
    CartItem,
    ChatMessage,
    Customer,
    Feedback,
    NewsletterSubscriber,
    Product,
    WalkinCustomer,
)

# Invented people. Emails use example.com and phones use the 90000xxxxx block
# reserved here for demo rows only.
CUSTOMERS = [
    ('demo_asha', 'Asha Menon', 'asha.menon@example.com', '9000000001',
     '12 Demo Street, Vadakara', 'Vadakara'),
    ('demo_rahul', 'Rahul Nair', 'rahul.nair@example.com', '9000000002',
     '48 Sample Road, Kozhikode', 'Kozhikode'),
    ('demo_meera', 'Meera Pillai', 'meera.pillai@example.com', '9000000003',
     '7 Test Lane, Kannur', 'Kannur'),
]

# (customer index, days ago, payment method, payment status, order status, [(product index, qty)])
ORDERS = [
    (0, 9, 'COD', 'Paid', 'Delivered', [(0, 1), (12, 2)]),
    (1, 7, 'Online (UPI)', 'Paid', 'Delivered', [(3, 1)]),
    (2, 5, 'COD', 'Pending', 'Shipped', [(7, 1), (21, 4)]),
    (0, 4, 'Cash', 'Paid', 'Delivered', [(30, 2)]),
    (1, 2, 'COD', 'Pending', 'Packed', [(5, 1)]),
    (2, 1, 'Online (UPI)', 'Pending', 'Placed', [(15, 3), (44, 1)]),
    (0, 0, 'COD', 'Pending', 'Placed', [(2, 1)]),
]

WALKIN = ('Demo Walk-in Customer', '9000000009', 'walkin@example.com',
          '3 Sample Street, Vadakara')

CHAT = [
    ('Hello, do you have the wall hung basin in stock?', 'buyer'),
    ('Yes, it is in stock. Delivery in Vadakara takes 2-3 days.', 'ai'),
    ('Thanks, I will place the order today.', 'buyer'),
]


class Command(BaseCommand):
    help = 'Clear the shop tables and load invented demo products, customers and orders.'

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Clearing demo tables...')
        ChatMessage.objects.all().delete()
        CartItem.objects.all().delete()
        Feedback.objects.all().delete()
        BillItem.objects.all().delete()
        Bill.objects.all().delete()
        NewsletterSubscriber.objects.all().delete()
        WalkinCustomer.objects.all().delete()
        Customer.objects.all().delete()
        Product.objects.all().delete()
        Brand.objects.all().delete()

        # Demo customers are ordinary users; superusers created with
        # createsuperuser are left alone.
        User.objects.filter(username__in=[c[0] for c in CUSTOMERS]).delete()

        self.stdout.write('Creating brands and products...')
        brands = {}
        for name, description in BRANDS:
            brands[name] = Brand.objects.create(name=name, description=description)

        products = []
        missing_images = 0
        for name, brand, category, price, stock, is_offer, offer_percent, image, description in PRODUCTS:
            p = Product.objects.create(
                name=name,
                brand=brands.get(brand),
                price=Decimal(price),
                category=category,
                stock=stock,
                is_offer=is_offer,
                offer_percent=offer_percent,
                image='images/' + image,
                description=description,
            )
            products.append(p)

        self.stdout.write('Creating demo customers...')
        customers = []
        for username, full_name, email, phone, address, location in CUSTOMERS:
            user = User.objects.create_user(
                username=username, email=email, password='demo-customer-pass'
            )
            first, _, last = full_name.partition(' ')
            user.first_name, user.last_name = first, last
            user.save()
            customers.append(Customer.objects.create(
                user=user, phone=phone, address=address, location=location
            ))

        self.stdout.write('Creating demo orders...')
        now = timezone.now()
        for cust_idx, days_ago, method, pay_status, order_status, items in ORDERS:
            customer = customers[cust_idx]
            user = customer.user
            total = Decimal('0.00')
            lines = []
            for p_idx, qty in items:
                product = products[p_idx]
                price = product.get_offer_price()
                lines.append((product, qty, price))
                total += price * qty
            bill = Bill.objects.create(
                customer=customer,
                total_amount=total,
                payment_method=method,
                payment_status=pay_status,
                order_status=order_status,
                billing_name=user.get_full_name(),
                billing_email=user.email,
                billing_phone=customer.phone,
                billing_location=customer.location,
                billing_address=customer.address,
            )
            for product, qty, price in lines:
                BillItem.objects.create(bill=bill, product=product, quantity=qty, price=price)
            Bill.objects.filter(pk=bill.pk).update(created_at=now - timedelta(days=days_ago))

        self.stdout.write('Creating a demo walk-in sale...')
        name, phone, email, address = WALKIN
        walkin = WalkinCustomer.objects.create(name=name, phone=phone, email=email, address=address)
        walkin_bill = Bill.objects.create(
            walkin_customer=walkin,
            is_walkin=True,
            total_amount=products[1].get_offer_price(),
            payment_method='Cash',
            payment_status='Paid',
            order_status='Delivered',
            billing_name=name,
            billing_phone=phone,
            billing_email=email,
            billing_address=address,
        )
        BillItem.objects.create(
            bill=walkin_bill, product=products[1], quantity=1, price=products[1].get_offer_price()
        )

        self.stdout.write('Creating demo chat, feedback and newsletter rows...')
        buyer = customers[0].user
        ai_user, _ = User.objects.get_or_create(
            username='Malabar AI', defaults={'email': 'ai@example.com', 'is_staff': True}
        )
        if not ai_user.is_staff:
            ai_user.is_staff = True
            ai_user.save()
        for text, who in CHAT:
            ChatMessage.objects.create(
                buyer=buyer,
                sender=buyer if who == 'buyer' else ai_user,
                message=text,
                is_read=True,
            )
        Feedback.objects.create(
            product=products[0], user=buyer, rating=5,
            comment='Good quality basin, well packed.',
        )
        for email in ('asha.menon@example.com', 'rahul.nair@example.com'):
            NewsletterSubscriber.objects.create(email=email)

        admin_password = os.environ.get('DEMO_ADMIN_PASSWORD', 'demo-admin-pass')
        admin, created = User.objects.get_or_create(
            username='admin', defaults={'email': 'admin@example.com', 'is_staff': True,
                                        'is_superuser': True}
        )
        admin.is_staff = admin.is_superuser = True
        admin.set_password(admin_password)
        admin.save()

        self.stdout.write(self.style.SUCCESS(
            'Seeded %d brands, %d products, %d customers, %d orders.'
            % (len(BRANDS), len(products), len(customers), len(ORDERS) + 1)
        ))
        self.stdout.write(
            'Admin login: admin / %s%s' % (
                admin_password,
                '' if os.environ.get('DEMO_ADMIN_PASSWORD') else
                '  (default - set DEMO_ADMIN_PASSWORD or change it after logging in)',
            )
        )
        self.stdout.write(
            'Customer login: demo_asha / demo-customer-pass'
        )
        if missing_images:
            self.stdout.write(self.style.WARNING('%d products reference a missing image.' % missing_images))
