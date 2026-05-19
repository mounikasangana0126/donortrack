from django.contrib import admin
from django.utils.html import format_html
from .models import Campaign, Donation


class DonationInline(admin.TabularInline):
    model        = Donation
    extra        = 0
    readonly_fields = ['donated_at']
    fields       = ['donor_name', 'amount', 'message', 'verified', 'donated_at']


@admin.register(Campaign)
class CampaignAdmin(admin.ModelAdmin):
    list_display  = ['title', 'ngo_name', 'goal_amount', 'raised_display',
                     'progress_display', 'donor_count', 'status', 'deadline']
    list_filter   = ['status', 'ngo_name']
    search_fields = ['title', 'ngo_name', 'description']
    inlines       = [DonationInline]
    readonly_fields = ['raised_display', 'progress_display', 'donor_count']

    def raised_display(self, obj):
        return f'₹{obj.raised_amount:,.0f}'
    raised_display.short_description = 'Raised'

    def progress_display(self, obj):
        pct = obj.progress_pct
        color = '#10b981' if pct >= 100 else '#4f46e5'
        return format_html(
            '<div style="width:120px;background:#eee;border-radius:4px;height:10px;">'
            '<div style="width:{}%;background:{};border-radius:4px;height:10px;"></div>'
            '</div> {}%', min(pct, 100), color, pct)
    progress_display.short_description = 'Progress'


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display  = ['donor_name', 'amount', 'campaign', 'verified', 'donated_at']
    list_filter   = ['verified', 'campaign', 'donated_at']
    search_fields = ['donor_name', 'message']
    readonly_fields = ['donated_at']
