from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db.models import Sum, Count
from django.utils import timezone
from django.contrib import messages
from .models import Campaign, Donation
from .forms import DonationForm, CampaignForm, PRESET_AMOUNTS


def login_required_dashboard(view_fn):
    """Simple decorator — redirects to admin login if not authenticated."""
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f'/admin/login/?next={request.path}')
        return view_fn(request, *args, **kwargs)
    return wrapper


# ── Public pages ─────────────────────────────────────────────────────────────

def home(request):
    campaigns = Campaign.objects.filter(status=Campaign.STATUS_ACTIVE)
    stats = Donation.objects.filter(verified=True).aggregate(
        total_raised=Sum('amount'),
        total_donors=Count('id'),
    )
    return render(request, 'home.html', {
        'campaigns':       campaigns,
        'total_raised':    stats['total_raised'] or 0,
        'total_donors':    stats['total_donors'] or 0,
        'total_campaigns': campaigns.count(),
    })


def campaign_detail(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    return render(request, 'campaign_detail.html', {
        'campaign':         campaign,
        'form':             DonationForm(),
        'preset_amounts':   PRESET_AMOUNTS,
        'recent_donations': campaign.donations.filter(verified=True)[:5],
    })


def donate(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk, status=Campaign.STATUS_ACTIVE)
    if request.method != 'POST':
        return redirect('campaign_detail', pk=pk)

    form = DonationForm(request.POST)
    if form.is_valid():
        donation = form.save(commit=False)
        donation.campaign   = campaign
        donation.donor_name = donation.donor_name or 'Anonymous'
        donation.save()
        return render(request, 'partials/donate_success.html', {
            'campaign': campaign,
            'donation': donation,
        })

    return render(request, 'partials/donation_form.html', {
        'campaign':       campaign,
        'form':           form,
        'preset_amounts': PRESET_AMOUNTS,
    })


# ── HTMX polling partials ─────────────────────────────────────────────────────

def progress_partial(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    return render(request, 'partials/progress_bar.html', {'campaign': campaign})


def feed_partial(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    donations = campaign.donations.filter(verified=True)[:8]
    return render(request, 'partials/donations_feed.html', {
        'campaign':  campaign,
        'donations': donations,
    })


# ── Dashboard ─────────────────────────────────────────────────────────────────

@login_required_dashboard
def dashboard(request):
    campaigns_qs = Campaign.objects.all()
    campaigns = [
        {'obj': c, 'raised': c.raised_amount, 'pct': c.progress_pct, 'donors': c.donor_count}
        for c in campaigns_qs
    ]
    platform_total = Donation.objects.filter(verified=True).aggregate(
        total=Sum('amount'))['total'] or 0

    return render(request, 'dashboard.html', {
        'campaigns':      campaigns,
        'platform_total': platform_total,
    })


@login_required_dashboard
def campaign_create(request):
    form = CampaignForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        campaign = form.save()
        messages.success(request, f'Campaign "{campaign.title}" created successfully.')
        return redirect('dashboard')
    return render(request, 'campaign_form.html', {'form': form, 'action': 'Create'})


@login_required_dashboard
def campaign_edit(request, pk):
    campaign = get_object_or_404(Campaign, pk=pk)
    form = CampaignForm(request.POST or None, instance=campaign)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Campaign "{campaign.title}" updated.')
        return redirect('dashboard')
    return render(request, 'campaign_form.html', {
        'form': form, 'campaign': campaign, 'action': 'Edit',
    })


@login_required_dashboard
def campaign_toggle_status(request, pk):
    """HTMX endpoint — toggles active ↔ ended, returns updated row partial."""
    campaign = get_object_or_404(Campaign, pk=pk)
    if request.method == 'POST':
        if campaign.status == Campaign.STATUS_ACTIVE:
            campaign.status = Campaign.STATUS_ENDED
        elif campaign.status == Campaign.STATUS_ENDED:
            campaign.status = Campaign.STATUS_ACTIVE
        else:
            campaign.status = Campaign.STATUS_ACTIVE
        campaign.save()

    c = campaign
    return render(request, 'partials/campaign_row.html', {
        'c': {
            'obj':    c,
            'raised': c.raised_amount,
            'pct':    c.progress_pct,
            'donors': c.donor_count,
        }
    })


@login_required_dashboard
def campaign_donations(request, pk):
    """Full donations list for one campaign."""
    campaign = get_object_or_404(Campaign, pk=pk)
    donations = campaign.donations.all().order_by('-donated_at')
    return render(request, 'campaign_donations.html', {
        'campaign':  campaign,
        'donations': donations,
    })
