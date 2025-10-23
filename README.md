#Task 1 
Create a Django view that interacts with the Onadata API to fetch and display form submissions.

<img width="1361" height="731" alt="available forms" src="https://github.com/user-attachments/assets/03d988b0-122c-44d1-97c4-4daf200882e5" />

The image above shows the list of available forms from the API.

<img width="1365" height="733" alt="form info in JSON" src="https://github.com/user-attachments/assets/d4d308ae-a28e-4814-9e10-ba46162a5d93" />

The image above shows the available forms in JSON.

Task #2 
Build a Django API using Django REST Framework with API authentication implemented using JWT or OAuth - Only authenticated users can access the API endpoints.
Log request and response details, and processing time (start time, end time, total duration) per user - stored in file system for simplicity (e.g., JSON or plain text with clear formatting).
Implement caching using Redis
Include a dynamic cache-busting mechanism (e.g., based on URL parameters, user roles, or time).

<img width="1365" height="767" alt="profile test" src="https://github.com/user-attachments/assets/e83258f4-7f9a-4a84-aa3a-d5478e62fa24" />

The image above shows the profile details of the user.

<img width="1365" height="767" alt="first ping" src="https://github.com/user-attachments/assets/045bf2a3-8a91-4259-8291-2ed376607a6a" />

The image above shows the first request. The request comes from the API.

<img width="1365" height="767" alt="second ping(cached)" src="https://github.com/user-attachments/assets/656c69bf-5e42-4331-a6c4-bd9babb893a2" />

The image above shows the second request which is cached.

The code below is the Cache-busting implementation
STATICFILES_STORAGE = "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"
