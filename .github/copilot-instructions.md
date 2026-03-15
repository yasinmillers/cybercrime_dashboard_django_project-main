# Copilot / AI Agent Instructions for this repository

Purpose: This is a small Django project for tracking cyber-crime complaints. Primary app responsibilities:
- `apps.accounts`: user registration/login (see [apps/accounts/urls.py](apps/accounts/urls.py)).
- `apps.complaints`: complaint model, file uploads, hashing and case-id generation (see [apps/complaints/models.py](apps/complaints/models.py), [apps/complaints/utils.py](apps/complaints/utils.py)).
- `apps.dashboard`: aggregates complaint stats and renders charts (see [apps/dashboard/views.py](apps/dashboard/views.py) and [templates/dashboard.html](templates/dashboard.html)).

Quick dev workflow (how to run locally):
- Install deps: `pip install -r requirements.txt` ([requirements.txt](requirements.txt)).
- Apply migrations: `python manage.py migrate` ([manage.py](manage.py)).
- Create admin: `python manage.py createsuperuser`.
- Run server: `python manage.py runserver`.
- Database: sqlite at `db.sqlite3` (configured in [cybercrime_dashboard/settings.py](cybercrime_dashboard/settings.py)).

Important patterns & conventions (project-specific):
- App layout: all Django apps live under `apps/` and are referenced in `INSTALLED_APPS` (see [cybercrime_dashboard/settings.py](cybercrime_dashboard/settings.py)).
- Templates directory: project-level `templates/` is used and `APP_DIRS=True` is enabled.
- Media handling: uploads saved to `MEDIA_ROOT` and served in development via `django.conf.urls.static.static` configured in [cybercrime_dashboard/urls.py](cybercrime_dashboard/urls.py).
- Evidence workflow: when a complaint includes an uploaded `evidence` file, the view computes MD5 and SHA256 via `calculate_hash(file)` in [apps/complaints/utils.py](apps/complaints/utils.py) and stores the digests on the model before saving (see [apps/complaints/views.py](apps/complaints/views.py)).
- Case IDs: `Complaint.case_id` default uses `generate_case_id()` in [apps/complaints/utils.py](apps/complaints/utils.py).
- Forms: views commonly use `form.save(commit=False)` to set extra fields (e.g., `reporter=request.user`) before `save()` (see [apps/complaints/views.py](apps/complaints/views.py) and [apps/accounts/views.py](apps/accounts/views.py)).

Integration & external deps:
- Chart rendering: dashboard uses Chart.js via CDN in [templates/dashboard.html](templates/dashboard.html).
- Image/file handling: Pillow is required for file uploads (listed in [requirements.txt](requirements.txt)).

Developer tips for edits and PRs (concise):
- Model changes: run `python manage.py makemigrations` and `migrate` and include migrations in PRs.
- When editing file-upload code, ensure `enctype="multipart/form-data"` in forms (see [templates/complaints/submit.html](templates/complaints/submit.html)).
- Verify `MEDIA_ROOT` exists locally when testing uploads; development serves media via project urls.
- Check `AUTH_USER_MODEL` in [cybercrime_dashboard/settings.py](cybercrime_dashboard/settings.py) before changing user-related models.

What not to change without coordination:
- `SECRET_KEY` and `DEBUG` are set for development in settings; handle production secrets separately.
- URL structure: top-level includes are defined in [cybercrime_dashboard/urls.py](cybercrime_dashboard/urls.py); prefer adding app-level routes under `apps/<app>/urls.py`.

Where to look for examples:
- Complaint hashing & file handling: [apps/complaints/views.py](apps/complaints/views.py) and [apps/complaints/utils.py](apps/complaints/utils.py).
- Dashboard aggregation: [apps/dashboard/views.py](apps/dashboard/views.py) and [templates/dashboard.html](templates/dashboard.html).
- Registration flow: [apps/accounts/views.py](apps/accounts/views.py) and [templates/accounts/register.html](templates/accounts/register.html).

If anything in these notes is unclear or you'd like more examples (tests, linting, CI), tell me which area to expand.
