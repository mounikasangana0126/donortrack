from django.db import models

# Create your models here.
import uuid
from django.db import models
from django.utils import timezone
from django.db.models import Sum


class Campaign(models.Model):
    STATUS_ACTIVE   = 'active'
    STATUS_ENDED    = 'ended'
    STATUS_DRAFT    = 'draft'
    STATUS_CHOICES  = [
        (STATUS_ACTIVE, 'Active'),
        (STATUS_ENDED,  'Ended'),
        (STATUS_DRAFT,  'Draft'),
    ]

    id           = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title        = models.CharField(max_length=200)
    description  = models.TextField()
    goal_amount  = models.DecimalField(max_digits=12, decimal_places=2)
    deadline     = models.DateField()
    status       = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_ACTIVE)
    ngo_name     = models.CharField(max_length=150, help_text='Organisation running this campaign')
    cover_emoji  = models.CharField(max_length=10, default='🌱', help_text='Emoji shown as campaign cover')
    created_at   = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    # ── aggregates ──────────────────────────────────────────
    @property
    def raised_amount(self):
        result = self.donations.filter(verified=True).aggregate(total=Sum('amount'))
        return result['total'] or 0

    @property
    def donor_count(self):
        return self.donations.filter(verified=True).count()

    @property
    def progress_pct(self):
        if not self.goal_amount:
            return 0
        pct = (self.raised_amount / self.goal_amount) * 100
        return min(round(pct, 1), 100)

    @property
    def days_left(self):
        delta = self.deadline - timezone.now().date()
        return max(delta.days, 0)

    @property
    def is_expired(self):
        return timezone.now().date() > self.deadline

    @property
    def remaining_amount(self):
        return max(self.goal_amount - self.raised_amount, 0)


class Donation(models.Model):
    campaign    = models.ForeignKey(Campaign, on_delete=models.CASCADE, related_name='donations')
    donor_name  = models.CharField(max_length=120, default='Anonymous', blank=True, null=True)
    amount      = models.DecimalField(max_digits=10, decimal_places=2)
    message     = models.TextField(blank=True, max_length=300)
    verified    = models.BooleanField(default=True,
                    help_text='Uncheck to mark payment as pending/failed')
    donated_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-donated_at']

    def __str__(self):
        return f"₹{self.amount} by {self.donor_name} → {self.campaign.title}"
