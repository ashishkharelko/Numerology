from django import forms

class NumerologyForm(forms.Form):
    name = forms.CharField(max_length=100, required=True, label="Full Name")
    dob = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=True, label="Date of Birth")
    gender = forms.ChoiceField(choices=[('M', 'Male'), ('F', 'Female')], required=True, label="Gender")
    mobile = forms.CharField(max_length=100, required=True, label="Mobile Number(s)", help_text="Enter one or more 10-digit mobile numbers separated by commas")