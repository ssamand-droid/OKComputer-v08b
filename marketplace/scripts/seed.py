#!/usr/bin/env python
"""
Seed script for the marketplace.

This script creates initial data for development and testing purposes.
"""

import os
import sys
import django
from django.conf import settings

# Add the project to the Python path
sys.path.insert(0, os.path.abspath('backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from accounts.models import (
    CustomerProfile, TechnicianProfile, Skill, TechnicianSkill,
    VerificationRequest, VerificationDocument
)
from services.models import (
    Category, Brand, DeviceModel, ServiceRequest, Bid
)
from payments.models import Escrow, Transaction
from django.utils import timezone
from datetime import timedelta
import random

User = get_user_model()

def create_categories():
    """Create service categories."""
    categories_data = [
        {
            'name_fa': 'تعمیرات الکترونیک',
            'name_en': 'Electronics Repair',
            'description_fa': 'تعمیر انواع دستگاه‌های الکترونیکی',
            'description_en': 'Repair of various electronic devices',
            'children': [
                {
                    'name_fa': 'تعمیر موبایل',
                    'name_en': 'Mobile Repair',
                    'description_fa': 'تعمیر انواع گوشی‌های موبایل',
                    'description_en': 'Repair of various mobile phones',
                },
                {
                    'name_fa': 'تعمیر لپ‌تاپ',
                    'name_en': 'Laptop Repair',
                    'description_fa': 'تعمیر انواع لپ‌تاپ و کامپیوتر',
                    'description_en': 'Repair of various laptops and computers',
                },
            ]
        },
        {
            'name_fa': 'خدمات خانگی',
            'name_en': 'Home Services',
            'description_fa': 'خدمات مورد نیاز منزل',
            'description_en': 'Required home services',
            'children': [
                {
                    'name_fa': 'لوله‌کشی',
                    'name_en': 'Plumbing',
                    'description_fa': 'خدمات لوله‌کشی و تاسیسات',
                    'description_en': 'Plumbing and installation services',
                },
                {
                    'name_fa': 'برقکاری',
                    'name_en': 'Electrical',
                    'description_fa': 'خدمات برقکاری و سیم‌کشی',
                    'description_en': 'Electrical and wiring services',
                },
            ]
        },
        {
            'name_fa': 'وسایل نقلیه',
            'name_en': 'Vehicles',
            'description_fa': 'تعمیر و نگهداری وسایل نقلیه',
            'description_en': 'Vehicle repair and maintenance',
            'children': [
                {
                    'name_fa': 'تعمیر خودرو',
                    'name_en': 'Car Repair',
                    'description_fa': 'تعمیر انواع خودرو',
                    'description_en': 'Repair of various cars',
                },
                {
                    'name_fa': 'تعمیر موتورسیکلت',
                    'name_en': 'Motorcycle Repair',
                    'description_fa': 'تعمیر انواع موتورسیکلت',
                    'description_en': 'Repair of various motorcycles',
                },
            ]
        }
    ]
    
    categories = []
    for cat_data in categories_data:
        # Create parent category
        category = Category.objects.create(
            name_fa=cat_data['name_fa'],
            name_en=cat_data['name_en'],
            description_fa=cat_data['description_fa'],
            description_en=cat_data['description_en'],
            is_active=True
        )
        categories.append(category)
        
        # Create children
        for child_data in cat_data.get('children', []):
            child = Category.objects.create(
                name_fa=child_data['name_fa'],
                name_en=child_data['name_en'],
                description_fa=child_data['description_fa'],
                description_en=child_data['description_en'],
                parent=category,
                is_active=True
            )
            categories.append(child)
    
    return categories

def create_brands():
    """Create device brands."""
    brands_data = [
        {'name_fa': 'سامسونگ', 'name_en': 'Samsung', 'category': 'mobile'},
        {'name_fa': 'اپل', 'name_en': 'Apple', 'category': 'mobile'},
        {'name_fa': 'شیائومی', 'name_en': 'Xiaomi', 'category': 'mobile'},
        {'name_fa': 'هواوی', 'name_en': 'Huawei', 'category': 'mobile'},
        {'name_fa': 'دل', 'name_en': 'Dell', 'category': 'laptop'},
        {'name_fa': 'اچ‌پی', 'name_en': 'HP', 'category': 'laptop'},
        {'name_fa': 'لنوو', 'name_en': 'Lenovo', 'category': 'laptop'},
        {'name_fa': 'ایسوس', 'name_en': 'ASUS', 'category': 'laptop'},
    ]
    
    # Get categories
    mobile_cat = Category.objects.filter(name_en='Mobile Repair').first()
    laptop_cat = Category.objects.filter(name_en='Laptop Repair').first()
    
    brands = []
    for brand_data in brands_data:
        category = mobile_cat if brand_data['category'] == 'mobile' else laptop_cat
        if category:
            brand = Brand.objects.create(
                name_fa=brand_data['name_fa'],
                name_en=brand_data['name_en'],
                category=category,
                is_active=True
            )
            brands.append(brand)
    
    return brands

def create_skills():
    """Create technician skills."""
    skills_data = [
        # Mobile skills
        {'name_fa': 'تعمیر صفحه نمایش', 'name_en': 'Screen Repair', 'category': 'Mobile Repair'},
        {'name_fa': 'تعویض باتری', 'name_en': 'Battery Replacement', 'category': 'Mobile Repair'},
        {'name_fa': 'تعمیر برد', 'name_en': 'Board Repair', 'category': 'Mobile Repair'},
        {'name_fa': 'بازیابی اطلاعات', 'name_en': 'Data Recovery', 'category': 'Mobile Repair'},
        
        # Laptop skills
        {'name_fa': 'تعمیر مادربرد', 'name_en': 'Motherboard Repair', 'category': 'Laptop Repair'},
        {'name_fa': 'تعویض هارد', 'name_en': 'Hard Drive Replacement', 'category': 'Laptop Repair'},
        {'name_fa': 'تعمیر کارت گرافیک', 'name_en': 'Graphics Card Repair', 'category': 'Laptop Repair'},
        {'name_fa': 'نصب ویندوز', 'name_en': 'Windows Installation', 'category': 'Laptop Repair'},
        
        # Plumbing skills
        {'name_fa': 'لوله‌کشی آب', 'name_en': 'Water Plumbing', 'category': 'Plumbing'},
        {'name_fa': 'لوله‌کشی گاز', 'name_en': 'Gas Plumbing', 'category': 'Plumbing'},
        {'name_fa': 'تعمیر شیرآلات', 'name_en': 'Faucet Repair', 'category': 'Plumbing'},
        {'name_fa': 'رفع گرفتگی', 'name_en': 'Clog Removal', 'category': 'Plumbing'},
        
        # Electrical skills
        {'name_fa': 'سیم‌کشی ساختمان', 'name_en': 'Building Wiring', 'category': 'Electrical'},
        {'name_fa': 'نصب کلید و پریز', 'name_en': 'Switch and Socket Installation', 'category': 'Electrical'},
        {'name_fa': 'تعمیر لوستر', 'name_en': 'Chandelier Repair', 'category': 'Electrical'},
        {'name_fa': 'نصب آیفون', 'name_en': 'Intercom Installation', 'category': 'Electrical'},
    ]
    
    skills = []
    for skill_data in skills_data:
        category = Category.objects.filter(name_en=skill_data['category']).first()
        if category:
            skill = Skill.objects.create(
                name_fa=skill_data['name_fa'],
                name_en=skill_data['name_en'],
                category=category,
                is_active=True
            )
            skills.append(skill)
    
    return skills

def create_users():
    """Create sample users."""
    users_data = [
        {
            'email': 'admin@marketplace.com',
            'username': 'admin',
            'first_name': 'مدیر',
            'last_name': 'سیستم',
            'user_type': 'customer',
            'is_staff': True,
            'is_superuser': True,
        },
        {
            'email': 'customer1@example.com',
            'username': 'customer1',
            'first_name': 'علی',
            'last_name': 'احمدی',
            'user_type': 'customer',
            'phone_number': '09123456789',
        },
        {
            'email': 'customer2@example.com',
            'username': 'customer2',
            'first_name': 'زهرا',
            'last_name': 'محمدی',
            'user_type': 'customer',
            'phone_number': '09123456790',
        },
        {
            'email': 'technician1@example.com',
            'username': 'technician1',
            'first_name': 'رضا',
            'last_name': 'کریمی',
            'user_type': 'technician',
            'phone_number': '09123456791',
        },
        {
            'email': 'technician2@example.com',
            'username': 'technician2',
            'first_name': 'مریم',
            'last_name': 'صادقی',
            'user_type': 'technician',
            'phone_number': '09123456792',
        },
        {
            'email': 'technician3@example.com',
            'username': 'technician3',
            'first_name': 'حسین',
            'last_name': 'موسوی',
            'user_type': 'technician',
            'phone_number': '09123456793',
        },
    ]
    
    users = []
    for user_data in users_data:
        user = User.objects.create_user(
            email=user_data['email'],
            username=user_data['username'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            password='password123',
            user_type=user_data['user_type'],
            phone_number=user_data.get('phone_number', ''),
            is_staff=user_data.get('is_staff', False),
            is_superuser=user_data.get('is_superuser', False),
        )
        users.append(user)
        
        # Create profile
        if user.user_type == 'customer':
            CustomerProfile.objects.create(
                user=user,
                company_name=f"شرکت {user.first_name}" if random.choice([True, False]) else '',
                address=f"تهران، خیابان {user.first_name}"
            )
        else:
            technician = TechnicianProfile.objects.create(
                user=user,
                bio=f"متخصص با تجربه در زمینه‌های مختلف",
                experience_years=random.randint(1, 15),
                hourly_rate=random.randint(100, 500) * 1000,  # 100k to 500k Toman
                rating=random.uniform(3.5, 5.0),
                total_reviews=random.randint(10, 100),
                successful_services=random.randint(20, 200),
            )
            
            # Add random skills
            skills = list(Skill.objects.all())
            user_skills = random.sample(skills, min(5, len(skills)))
            for skill in user_skills:
                TechnicianSkill.objects.create(
                    technician_profile=technician,
                    skill=skill,
                    proficiency_level=random.randint(3, 5),
                    years_experience=random.randint(1, 10),
                    certified=random.choice([True, False])
                )
    
    return users

def create_service_requests():
    """Create sample service requests."""
    customers = User.objects.filter(user_type='customer')
    categories = Category.objects.filter(is_active=True)
    
    requests_data = [
        {
            'title': 'تعمیر صفحه نمایش آیفون',
            'description': 'صفحه نمایش گوشی آیفون من شکسته است و نیاز به تعمیر دارد.',
            'budget': 2000000,
            'category': 'Mobile Repair',
            'priority': 'high',
        },
        {
            'title': 'نصب لوستر در سالن پذیرایی',
            'description': 'می‌خواهم یک لوستر جدید در سالن پذیرایی نصب کنم.',
            'budget': 500000,
            'category': 'Electrical',
            'priority': 'medium',
        },
        {
            'title': 'رفع گرفتگی لوله فاضلاب',
            'description': 'لوله فاضلاب آشپزخانه گرفته شده و نیاز به لوله‌کشی دارد.',
            'budget': 300000,
            'category': 'Plumbing',
            'priority': 'urgent',
        },
        {
            'title': 'تعمیر لپ‌تاپ دل',
            'description': 'لپ‌تاپ من روشن نمی‌شود و باید بررسی شود.',
            'budget': 1500000,
            'category': 'Laptop Repair',
            'priority': 'high',
        },
    ]
    
    service_requests = []
    for req_data in requests_data:
        category = Category.objects.filter(name_en=req_data['category']).first()
        if category and customers.exists():
            customer = random.choice(customers)
            service_request = ServiceRequest.objects.create(
                customer=customer,
                category=category,
                title=req_data['title'],
                description=req_data['description'],
                budget=req_data['budget'],
                location='تهران',
                priority=req_data['priority'],
                status='published',
                published_at=timezone.now()
            )
            service_requests.append(service_request)
    
    return service_requests

def create_bids():
    """Create sample bids for service requests."""
    technicians = User.objects.filter(user_type='technician', is_verified=True)
    service_requests = ServiceRequest.objects.filter(status='published')
    
    bids = []
    for service_request in service_requests:
        # Create 2-4 bids for each request
        num_bids = random.randint(2, 4)
        selected_technicians = random.sample(list(technicians), min(num_bids, len(technicians)))
        
        for technician in selected_technicians:
            bid = Bid.objects.create(
                service_request=service_request,
                technician=technician,
                price=service_request.budget * random.uniform(0.8, 1.2),
                timeline=random.randint(1, 7),
                message=f"قادر به انجام این کار در {service_request.category.name_fa} هستم."
            )
            bids.append(bid)
    
    return bids

def create_verification_requests():
    """Create verification requests for technicians."""
    technicians = TechnicianProfile.objects.filter(verification_status='pending')
    
    for technician in technicians:
        # Create verification request
        verification_request = VerificationRequest.objects.create(
            technician_profile=technician,
            notes='درخواست تأیید حساب متخصص',
        )
        
        # Add some documents
        document_types = ['certificate', 'id_card', 'other']
        for doc_type in document_types:
            VerificationDocument.objects.create(
                technician_profile=technician,
                document_type=doc_type,
                description=f"سند {doc_type} برای تأیید هویت",
                is_authentic=True
            )
        
        # Approve some technicians randomly
        if random.choice([True, False]):
            verification_request.approve(
                User.objects.filter(is_superuser=True).first(),
                'متخصص تأیید شد'
            )

def main():
    """Main function to run all seed operations."""
    print("🌱 Starting database seeding...")
    
    try:
        # Create categories
        print("📂 Creating categories...")
        categories = create_categories()
        print(f"✅ Created {len(categories)} categories")
        
        # Create brands
        print("🏷️ Creating brands...")
        brands = create_brands()
        print(f"✅ Created {len(brands)} brands")
        
        # Create skills
        print("🛠️ Creating skills...")
        skills = create_skills()
        print(f"✅ Created {len(skills)} skills")
        
        # Create users
        print("👥 Creating users...")
        users = create_users()
        print(f"✅ Created {len(users)} users")
        
        # Create verification requests
        print("🔐 Creating verification requests...")
        create_verification_requests()
        print("✅ Created verification requests")
        
        # Create service requests
        print("📋 Creating service requests...")
        service_requests = create_service_requests()
        print(f"✅ Created {len(service_requests)} service requests")
        
        # Create bids
        print("💰 Creating bids...")
        bids = create_bids()
        print(f"✅ Created {len(bids)} bids")
        
        print("\n🎉 Database seeding completed successfully!")
        print("\nDemo accounts:")
        print("- Admin: admin@marketplace.com / password123")
        print("- Customer: customer1@example.com / password123")
        print("- Technician: technician1@example.com / password123")
        
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()