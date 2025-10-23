import json
import requests
from datetime import datetime
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views import View


class HomePageView(View):
    def get(self, request):
        return render(request, 'project/home.html')


class OnadataFormView(View):
    """Display Onadata form submissions using templates."""

    def get(self, request, form_id):
        try:
            api_url = f"https://api.ona.io/api/v1/data/{form_id}"
            response = requests.get(api_url, timeout=30)

            if response.status_code == 200:
                submissions = response.json()
                if isinstance(submissions, list) and len(submissions) > 0:
                    return self.display_submissions_table(request, form_id, submissions)
                else:
                    return self.display_single_submission(request, form_id, submissions)
            else:
                return render(request, 'project/error.html', {
                    'form_id': form_id,
                    'error_message': f"API returned status {response.status_code}",
                    'suggestion': 'Please check if the form ID is correct and try again.'
                })
        except Exception as e:
            return render(request, 'project/error.html', {
                'form_id': form_id,
                'error_message': str(e),
                'suggestion': 'This might be a network issue or invalid form ID.'
            })

    def display_submissions_table(self, request, form_id, submissions):
        """Display multiple submissions in a table."""
        processed_submissions = []
        for submission in submissions[:50]:
            processed_submissions.append({
                'id': submission.get('_id', 'N/A'),
                'submission_time': submission.get('_submission_time', 'N/A'),
                'device_id': submission.get('deviceid', 'N/A'),
                'status': submission.get('_status', 'unknown'),
                'main_data': self.extract_main_data(submission),
                'duration': submission.get('_duration', 'N/A'),
            })

        context = {
            'form_id': form_id,
            'submissions_count': len(submissions),
            'submissions': processed_submissions,
            'has_more': len(submissions) > 50,
            'unique_devices': self.get_unique_devices(submissions),
            'date_range': self.get_date_range(submissions),
            'form_name': self.get_form_name(submissions),
            'form_type': self.get_form_type(submissions),
            'form_features': self.get_form_features(submissions),
            'sample_submission': self.get_sample_submission(submissions),
        }
        return render(request, 'project/form_submissions.html', context)

    def display_single_submission(self, request, form_id, submission):
        context = {
            'form_id': form_id,
            'submission': submission,
            'json_data': json.dumps(submission, indent=2)
        }
        return render(request, 'project/single_submission.html', context)

    # Helper functions
    def get_unique_devices(self, submissions):
        return len({sub.get('deviceid') for sub in submissions if sub.get('deviceid')})

    def get_date_range(self, submissions):
        dates = [sub.get('_submission_time', '')[:10] for sub in submissions if sub.get('_submission_time')]
        return f"{min(dates)} to {max(dates)}" if dates else "Unknown"

    def get_form_name(self, submissions):
        return submissions[0].get('_xform_id_string', "Unknown Form") if submissions else "Unknown Form"

    def extract_main_data(self, submission):
        main_fields = []
        for key, value in submission.items():
            if not key.startswith('_') and key not in ['imei', 'deviceid', 'formhub/uuid']:
                if isinstance(value, (str, int, float)) and len(str(value)) < 20:
                    main_fields.append(f"{key}: {value}")
        return ", ".join(main_fields[:3])

    def get_form_type(self, submissions):
        if not submissions:
            return "Unknown"
        sample = submissions[0]
        sample_keys = sample.keys()
        
        if 'KC_DIARY' in sample.get('_xform_id_string', ''):
            return "Diary/Survey Form"
        elif any(k.startswith('q') for k in sample_keys):
            return "Questionnaire"
        return "Data Collection Form"

    def get_form_features(self, submissions):
        if not submissions:
            return []
        sample = submissions[0]
        sample_keys = sample.keys()
        
        features = []
        if any(day in k for k in sample_keys for day in ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']):
            features.append("Daily entries tracking")
        if any(k.startswith('q') for k in sample_keys):
            features.append("Multiple question sections")
        if 'int_name' in sample:
            features.append("Interviewer information")
        if '_duration' in sample:
            features.append("Timing and device tracking")
        if any(k.startswith('A/') for k in sample_keys):
            features.append("Categorical data collection")
        return features or ["General data collection"]

    def get_sample_submission(self, submissions):
        if not submissions:
            return None
        sample = submissions[0]
        return {
            'id': sample.get('_id', 'N/A'),
            'json_data': json.dumps(sample, indent=2)
        }


class OnadataFormJSONView(View):
    """Return raw JSON data from Onadata API."""
    def get(self, request, form_id):
        try:
            api_url = f"https://api.ona.io/api/v1/data/{form_id}"
            response = requests.get(api_url, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return JsonResponse({
                    'form_id': form_id,
                    'submissions_count': len(data) if isinstance(data, list) else 1,
                    'data': data
                }, json_dumps_params={'indent': 2})
            else:
                return JsonResponse({'error': f'API returned status {response.status_code}'}, status=response.status_code)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)


class DiscoverFormsView(View):
    """Discover public forms available on Onadata."""
    def get(self, request):
        try:
            api_url = "https://api.ona.io/api/v1/forms"
            response = requests.get(api_url, timeout=30)
            if response.status_code == 200:
                forms = response.json()
                return render(request, 'project/discover_forms.html', {
                    'forms': forms,
                    'forms_count': len(forms)
                })
            else:
                return render(request, 'project/error.html', {
                    'form_id': 'N/A',
                    'error_message': f"API returned status {response.status_code}",
                    'suggestion': "Try again later or check API availability."
                })
        except Exception as e:
            return render(request, 'project/error.html', {
                'form_id': 'N/A',
                'error_message': str(e),
                'suggestion': 'Could not fetch forms. Check your connection.'
            })
