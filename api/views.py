from django.shortcuts import render
import time
import hashlib
import logging
import requests
from django.core.cache import cache
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import UserRateThrottle

api_logger = logging.getLogger('api_logger')


class CachedOnadataAPIView(APIView):
    permission_classes = [IsAuthenticated]
    throttle_classes = [UserRateThrottle]

    def get_cache_key(self, request, form_id=None):
        user_role = 'admin' if request.user.is_staff else 'user'
        time_window = int(time.time() // 300)
        query_string = str(sorted(request.GET.items()))
        user_id = request.user.id

        parts = [
            request.path,
            f"user:{user_id}",
            f"role:{user_role}",
            f"time:{time_window}",
            f"query:{query_string}",
        ]
        if form_id:
            parts.append(f"form:{form_id}")

        key = ":".join(parts)
        return f"onadata:{hashlib.md5(key.encode()).hexdigest()}"

    def bust_cache(self, pattern=None):
        if pattern == 'all':
            cache.clear()
            return True
        return False

    def log_api_call(self, request, form_id, response_time, status_code, cache_hit=False):
        data = {
            'user': request.user.username,
            'user_id': request.user.id,
            'path': request.path,
            'method': request.method,
            'form_id': form_id,
            'response_time': response_time,
            'status_code': status_code,
            'cache_hit': cache_hit,
            'timestamp': time.time(),
        }
        api_logger.info(
            f"API Call - {data['user']} | Form: {data['form_id']} | "
            f"Cache: {'HIT' if cache_hit else 'MISS'} | {response_time:.3f}s",
            extra=data
        )


class OnadataFormsAPIView(CachedOnadataAPIView):
    def get(self, request):
        start = time.time()
        cache_key = self.get_cache_key(request)
        cached = cache.get(cache_key)

        if cached is not None:
            elapsed = time.time() - start
            self.log_api_call(request, 'forms_list', elapsed, 200, cache_hit=True)
            return Response({'data': cached, 'source': 'cache', 'time': elapsed})

        try:
            res = requests.get("https://api.ona.io/api/v1/forms", timeout=10)
            elapsed = time.time() - start

            if res.status_code == 200:
                data = res.json()
                cache.set(cache_key, data, settings.CACHE_TTL)
                self.log_api_call(request, 'forms_list', elapsed, 200)
                return Response({'data': data, 'source': 'api', 'time': elapsed})
            else:
                self.log_api_call(request, 'forms_list', elapsed, res.status_code)
                return Response({'error': res.text}, status=res.status_code)
        except Exception as e:
            elapsed = time.time() - start
            self.log_api_call(request, 'forms_list', elapsed, 500)
            return Response({'error': str(e)}, status=500)


class OnadataFormSubmissionsAPIView(CachedOnadataAPIView):
    def get(self, request, form_id):
        start = time.time()
        cache_key = self.get_cache_key(request, form_id)
        cached = cache.get(cache_key)

        if cached is not None:
            elapsed = time.time() - start
            self.log_api_call(request, form_id, elapsed, 200, cache_hit=True)
            return Response({'data': cached, 'source': 'cache', 'time': elapsed})

        try:
            res = requests.get(f"https://api.ona.io/api/v1/data/{form_id}", timeout=10)
            elapsed = time.time() - start

            if res.status_code == 200:
                data = res.json()
                ttl = self.get_dynamic_ttl(data, request.user)
                cache.set(cache_key, data, ttl)
                self.log_api_call(request, form_id, elapsed, 200)
                return Response({
                    'form_id': form_id,
                    'data': data,
                    'source': 'api',
                    'time': elapsed,
                    'ttl': ttl
                })
            else:
                self.log_api_call(request, form_id, elapsed, res.status_code)
                return Response({'error': res.text}, status=res.status_code)
        except Exception as e:
            elapsed = time.time() - start
            self.log_api_call(request, form_id, elapsed, 500)
            return Response({'error': str(e)}, status=500)

    def get_dynamic_ttl(self, data, user):
        base_ttl = 900
        if isinstance(data, list):
            if len(data) > 1000:
                base_ttl = 300
            elif len(data) < 10:
                base_ttl = 1800
        if user.is_staff:
            base_ttl = min(base_ttl, 300)
        return base_ttl


class CacheManagementAPIView(CachedOnadataAPIView):
    def post(self, request):
        pattern = request.data.get('pattern')
        if pattern == 'all':
            self.bust_cache('all')
            return Response({'message': 'All cache cleared'})
        return Response({'error': 'Specify pattern="all" to clear cache'}, status=400)

    def get(self, request):
        return Response({'message': 'Cache stats endpoint (to be implemented)'})


class UserProfileAPIView(CachedOnadataAPIView):
    def get(self, request):
        start = time.time()
        cache_key = self.get_cache_key(request)
        cached = cache.get(cache_key)

        if cached:
            elapsed = time.time() - start
            self.log_api_call(request, 'user_profile', elapsed, 200, cache_hit=True)
            return Response({'profile': cached, 'source': 'cache', 'time': elapsed})

        profile = {
            'username': request.user.username,
            'email': request.user.email,
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'is_staff': request.user.is_staff,
            'is_superuser': request.user.is_superuser,
            'last_login': str(request.user.last_login),
            'date_joined': str(request.user.date_joined),
        }

        cache.set(cache_key, profile, 600)
        elapsed = time.time() - start
        self.log_api_call(request, 'user_profile', elapsed, 200)
        return Response({'profile': profile, 'source': 'db', 'time': elapsed})
