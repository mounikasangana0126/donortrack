from django import forms
from .models import Donation, Campaign

PRESET_AMOUNTS = [100, 250, 500, 1000, 2500, 5000]

class DonationForm(forms.ModelForm):
    class Meta:
        model  = Donation
        fields = ['donor_name', 'amount', 'message']
        widgets = {
            'donor_name': forms.TextInput(attrs={
                'placeholder': 'Your name (or leave blank for Anonymous)',
                'x-model': 'donorName',
            }),
            'amount': forms.NumberInput(attrs={
                'placeholder': 'Enter amount in ₹',
                'min': '1',
                'step': '1',
                'x-model.number': 'amount',
                '@input': 'customAmount = true',
            }),
            'message': forms.Textarea(attrs={
                'rows': 2,
                'placeholder': 'Leave an encouraging message... (optional)',
                'maxlength': '300',
                'x-model': 'message',
            }),
        }
        labels = {
            'donor_name': 'Your name',
            'amount':     'Donation amount (₹)',
            'message':    'Message (optional)',
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError('Amount must be greater than ₹0.')
        return amount


class CampaignForm(forms.ModelForm):
    class Meta:
        model  = Campaign
        fields = ['title', 'description', 'ngo_name', 'goal_amount',
                  'deadline', 'cover_emoji', 'status']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g. Clean Water for Rural Andhra',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input', 'rows': 4,
                'placeholder': 'Describe the cause and how funds will be used...',
            }),
            'ngo_name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'e.g. WaterFirst India',
            }),
            'goal_amount': forms.NumberInput(attrs={
                'class': 'form-input', 'min': '1', 'step': '1',
                'placeholder': 'e.g. 250000',
            }),
            'deadline': forms.DateInput(attrs={
                'class': 'form-input', 'type': 'date',
            }),
            'cover_emoji': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': '🌱',
                'maxlength': '10',
                'style': 'font-size:24px; width:80px;',
            }),
            'status': forms.Select(attrs={'class': 'form-input'}),
        }
        labels = {
            'goal_amount': 'Fundraising goal (₹)',
            'cover_emoji': 'Cover emoji',
        }
