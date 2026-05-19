from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import random
from campaigns.models import Campaign, Donation

CAMPAIGNS = [
    dict(title='Clean Water for Rural Andhra',
         description='Providing clean drinking water access to 500 families in drought-hit villages of Andhra Pradesh through borewell installation and filtration units.',
         goal_amount=250000, cover_emoji='💧', ngo_name='WaterFirst India',
         deadline=date.today() + timedelta(days=45)),
    dict(title='Midday Meal for 1000 Children',
         description='Funding nutritious midday meals for government school children in Telangana for an entire academic year. One meal = one future.',
         goal_amount=180000, cover_emoji='🍱', ngo_name='Feed the Future NGO',
         deadline=date.today() + timedelta(days=30)),
    dict(title='Flood Relief — Assam 2024',
         description='Emergency relief kits for 200 flood-displaced families in Assam. Every rupee goes directly to aid.',
         goal_amount=500000, cover_emoji='🆘', ngo_name='Relief India Trust',
         deadline=date.today() + timedelta(days=15)),
    dict(title='Digital Classroom for Tribal Schools',
         description='Installing computers and internet in 10 tribal schools across Odisha so children can access digital education for the first time.',
         goal_amount=350000, cover_emoji='💻', ngo_name='EduReach Foundation',
         deadline=date.today() + timedelta(days=60)),
]

DONORS = ['Priya Sharma','Rahul Mehta','Anita Desai','Kiran Rao','Suresh Patel',
          'Deepa Nair','Vikram Singh','Lalitha Kumar','Anonymous','Ravi Teja',
          'Sneha Reddy','Arjun Kapoor','Meena Iyer','Sanjay Gupta','Pooja Shah']

MESSAGES = ['Keep up the great work!','Every drop counts.','Proud to contribute',
            'For a better tomorrow.','Stay strong!','','','']

class Command(BaseCommand):
    help = 'Seed demo data'

    def handle(self, *args, **kwargs):
        Campaign.objects.all().delete()
        for data in CAMPAIGNS:
            c = Campaign.objects.create(**data)
            target = float(c.goal_amount) * random.uniform(0.40, 0.85)
            raised = 0
            while raised < target:
                amt = random.choice([100,250,500,1000,2500,5000])
                if raised + amt > target * 1.1:
                    break
                Donation.objects.create(
                    campaign=c, donor_name=random.choice(DONORS),
                    amount=amt, message=random.choice(MESSAGES), verified=True)
                raised += amt
            self.stdout.write(f'  + {c.title}')
        self.stdout.write(self.style.SUCCESS('Seed complete!'))
