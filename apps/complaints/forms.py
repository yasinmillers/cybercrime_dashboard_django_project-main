from django import forms
from django.forms import ModelForm
from django.core.exceptions import ValidationError
from .models import Complaint, ForensicReport
from .utils import validate_evidence_file, get_file_info, get_evidence_type_from_mime


class ComplaintForm(ModelForm):
    reporter_contact = forms.CharField(required=False)
    incident_datetime = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
        input_formats=['%Y-%m-%dT%H:%M']
    )

    class Meta:
        model = Complaint
        fields = ['reporter_name', 'reporter_contact', 'city', 'crime_type', 'title', 'description', 'incident_datetime', 'evidence_type', 'evidence']

    def __init__(self, *args, **kwargs):
        # accept `user` kwarg to allow validation against authenticated user's email
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

    def clean_evidence(self):
        """Validate evidence file"""
        evidence = self.cleaned_data.get('evidence')
        if evidence:
            try:
                validate_evidence_file(evidence)
            except ValidationError as e:
                raise forms.ValidationError(str(e))
        return evidence

    def clean(self):
        cleaned = super().clean()
        contact = cleaned.get('reporter_contact')
        user_email = None
        if self.user and getattr(self.user, 'is_authenticated', False):
            user_email = getattr(self.user, 'email', None)
        if not contact and not user_email:
            raise forms.ValidationError('Contact information is required to process complaints (provide contact or be logged in with an email).')
        return cleaned


class InvestigatorForm(ModelForm):
    class Meta:
        model=Complaint
        fields=['investigator','priority','status','investigation_notes']


class ForensicReportForm(ModelForm):
    class Meta:
        model = ForensicReport
        fields = ['title', 'report_file', 'notes']