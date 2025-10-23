import time
import json
import os
import logging
from datetime import datetime
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin

api_logger = logging.getLogger('api_logger')


class APILoggingMiddleware(MiddlewareMixin):
    def __call__(self, request):
        if not request.path.startswith('/api/'):
            return self.get_response(request)

        start = time.time()
        response = self.get_response(request)
        duration = round(time.time() - start, 4)

        self.log_request(request, response, duration)
        return response

    def log_request(self, request, response, duration):
        user = request.user.username if request.user.is_authenticated else 'anonymous'
        data = {
            'user': user,
            'path': request.path,
            'method': request.method,
            'status': response.status_code,
            'duration': duration,
            'query_params': dict(request.GET),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
            'ip': self.get_client_ip(request),
            'timestamp': datetime.now().isoformat(),
        }

        api_logger.info(
            f"{user} | {request.method} {request.path} | {response.status_code} | {duration}s",
            extra=data
        )
        self.log_to_json(data)

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        return x_forwarded_for.split(',')[0] if x_forwarded_for else request.META.get('REMOTE_ADDR')

    def log_to_json(self, data):
        log_dir = os.path.join(settings.BASE_DIR, 'logs')
        os.makedirs(log_dir, exist_ok=True)
        file_path = os.path.join(log_dir, f"api_requests_{datetime.now().strftime('%Y-%m-%d')}.json")

        with open(file_path, 'a') as f:
            f.write(json.dumps(data) + '\n')
