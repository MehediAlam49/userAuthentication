<a id="contents"></a>

# Contents

- [User Authentication](#user-authentication)
- [Description](#description)
- [Key Features](#key-features)
- [Tech Stack](#tech-stack)
- [Data Flow Diagram](#data-flow-diagram)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Run the Development Server](#run-the-development-server)
- [Environment Variables](#environment-variables)
- [Django Template Setup](#django-template-setup)
- [Page-by-Page Setup](#page-by-page-setup)
  - [1. Login Page](#1-login-page)
  - [2. Registration Page](#2-registration-page)
  - [3. Dashboard Page](#3-dashboard-page)
  - [4. Profile Page](#4-profile-page)
  - [5. Update Profile Page](#5-update-profile-page)
  - [6. Change Password Page](#6-change-password-page)
  - [7. Logout Action](#7-logout-action)
- [Django Tools Setup](#django-tools-setup)
  - [Project Settings](#project-settings)
  - [Models](#models)
  - [Forms](#forms)
  - [Views](#views)
  - [URL Routing](#url-routing)
  - [Migrations](#migrations)
  - [Admin Tool](#admin-tool)
  - [Static and Media Files](#static-and-media-files)
- [Context Data](#context-data)
- [Navigation Page](#navigation-page)
- [Usage](#usage)
- [Related Alternatives](#related-alternatives)
- [License](#license)
- [Contact](#contact)

## User Authentication

## Description

User Authentication is a Django application that provides a complete starting point for username-based account access. It is intended for developers building small web applications that need registration, login, protected pages, profile management, and password changes without introducing a separate frontend framework.

[Back to Contents](#contents)

## Key Features

- **Custom user model:** Extends Django's `AbstractUser` with `Admin` and `Guest` user types.
- **Account registration:** Creates a user and an associated profile after validating duplicate usernames, duplicate email addresses, and matching passwords.
- **Session authentication:** Uses Django's built-in authentication, login, logout, CSRF protection, and session middleware.
- **Protected dashboard:** Restricts the home page to authenticated users.
- **Profile management:** Updates full name, phone number, and profile photo through a Django `ModelForm`.
- **Password management:** Changes the authenticated user's password while preserving the current session.
- **Media support:** Serves uploaded profile photos during local development.
- **Reusable templates:** Shares navigation and Bootstrap assets through `master/base.html` and `master/navbar.html`.

[Back to Contents](#contents)

## Tech Stack

| Area                     | Technology                                                                   |
| ------------------------ | ---------------------------------------------------------------------------- |
| Backend                  | Python, Django 5.2.1                                                         |
| Authentication           | Django session authentication and custom `AbstractUser` model                |
| Database                 | SQLite                                                                       |
| Forms                    | Django Model Forms, `django-crispy-forms`, `crispy-bootstrap5`               |
| Media                    | Pillow                                                                       |
| Frontend                 | Django Templates, Bootstrap 5.3.3, Bootstrap Icons                           |
| Configuration dependency | `python-decouple` is installed but is not currently wired into `settings.py` |

[Back to Contents](#contents)

## Data Flow Diagram

The following vector diagram shows the current request flow. The moving CSS-styled lines represent requests and responses without raster-image scaling loss. The SVG is also available as [an image file](docs/authentication-dfd.svg) and renders directly in a browser.

<p align="center">
	<img src="docs/authentication-dfd.svg" alt="Animated data flow diagram for the Django user authentication application" width="900">
</p>

| Flow                   | Description                                                                    |
| ---------------------- | ------------------------------------------------------------------------------ |
| Browser -> URL router  | A visitor requests a named page or submits a form.                             |
| URL router -> view     | `userAuth.urls` includes the routes declared in `authApp.urls`.                |
| View -> authentication | Registration, login, logout, and password operations use Django auth services. |
| View -> database       | User and profile records are read or written through Django ORM models.        |
| View -> template       | The view renders a page and may pass form or message context.                  |
| Template -> browser    | The browser receives HTML, Bootstrap styling, and media URLs.                  |

[Back to Contents](#contents)

## Getting Started

### Prerequisites

- Python 3.10 or newer
- Git
- A virtual environment tool such as `venv`

### Installation

Clone the repository and install the pinned dependencies:

```bash
git clone https://github.com/MehediAlam49/userAuthentication.git
cd userAuthentication/userAuth

python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

Install the requirements and apply migrations:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py migrate
```

Create an administrator account when required:

```bash
python manage.py createsuperuser
```

### Run the Development Server

```bash
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in a browser. The Django admin is available at <http://127.0.0.1:8000/admin/>.

For deployment, set `DEBUG=False`, configure `ALLOWED_HOSTS`, rotate the secret key, use a production database and web server, and run `python manage.py collectstatic`.

[Back to Contents](#contents)

## Environment Variables

The current settings contain a development secret key directly in `settings.py` and do not read environment variables. Before deployment, move secrets and environment-specific values into a non-committed `.env` file and load them with `python-decouple`.

Example `.env`:

```env
DJANGO_SECRET_KEY=replace-with-a-long-random-value
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=example.com,www.example.com
```

Example settings integration:

```python
from decouple import config, Csv

SECRET_KEY = config("DJANGO_SECRET_KEY")
DEBUG = config("DJANGO_DEBUG", default=False, cast=bool)
ALLOWED_HOSTS = config("DJANGO_ALLOWED_HOSTS", default="localhost,127.0.0.1", cast=Csv())
```

Never commit real credentials or production secrets.

[Back to Contents](#contents)

## Django Template Setup

Templates live in `authApp/templates/`. The shared base template loads Bootstrap and defines the `body` block:

```html
<!-- authApp/templates/master/base.html -->
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{% block title %}User Authentication{% endblock %}</title>
  </head>
  <body>
    {% include "master/navbar.html" %} {% block body %}{% endblock body %}
  </body>
</html>
```

Extend the base template from a page:

```html
<!-- authApp/templates/home.html -->
{% extends "master/base.html" %} {% block title %}Dashboard{% endblock %} {%
block body %}
<main class="container py-4">
  <h1>Welcome, {{ request.user.username }}</h1>
</main>
{% endblock %}
```

Forms that upload a profile image must use `enctype="multipart/form-data"` and the view must receive `request.FILES`.

[Back to Contents](#contents)

## Page-by-Page Setup

The application is organized as a sequential authentication journey. Each page is connected through a named URL, a view function, and a template. The snippets below show the setup pattern used by this project.

### 1. Login Page

**Purpose:** Authenticate an existing user and start a Django session.

```text
URL:      /
Name:     loginPage
View:     authApp.views.loginPage
Template: authApp/templates/loginPage.html
Method:   GET displays the form; POST authenticates credentials
Success:  Redirects to the named home route
Failure:  Displays an error message and keeps the form visible
```

The template submits the credentials with the field names expected by the view:

```html
<form method="post">
  {% csrf_token %}
  <input type="text" name="username" required autocomplete="username" />
  <input
    type="password"
    name="password"
    required
    autocomplete="current-password"
  />
  <button type="submit">Login</button>
</form>
<a href="{% url 'registerPage' %}">Register</a>
```

The corresponding view delegates credential verification to Django's authentication backend:

```python
def loginPage(request):
  if request.method == "POST":
    user = authenticate(
      username=request.POST.get("username"),
      password=request.POST.get("password"),
    )
    if user is not None:
      login(request, user)
      return redirect("home")

  return render(request, "loginPage.html")
```

[Back to Contents](#contents)

### 2. Registration Page

**Purpose:** Create a custom user and one related profile record.

```text
URL:      /registerPage/
Name:     registerPage
View:     authApp.views.registerPage
Template: authApp/templates/registerPage.html
Method:   GET displays the form; POST validates and creates the account
Success:  Redirects to loginPage with a success message
Failure:  Redirects back with a validation message
```

The current registration fields are:

```html
<form method="post" enctype="multipart/form-data">
  {% csrf_token %}
  <input name="username" required />
  <input type="email" name="email" required />
  <select name="user_type" required>
    <option value="Admin">Admin</option>
    <option value="Guest">Guest</option>
  </select>
  <input type="password" name="password" required />
  <input type="password" name="confirm_password" required />
  <button type="submit">Sign Up</button>
</form>
```

The view checks matching passwords and uniqueness before calling `create_user`:

```python
if password != confirm_password:
  messages.error(request, "Passwords do not match.")
elif CustomUserModel.objects.filter(username=username).exists():
  messages.error(request, "Username already exists.")
elif CustomUserModel.objects.filter(email=email).exists():
  messages.error(request, "Email already exists.")
else:
  user = CustomUserModel.objects.create_user(
    username=username,
    email=email,
    user_type=user_type,
    password=password,
  )
  ProfileModel.objects.create(user=user)
  return redirect("loginPage")
```

The registration template currently displays a profile image input, but the current registration view does not save that uploaded value. Profile photos are saved through the update profile page.

[Back to Contents](#contents)

### 3. Dashboard Page

**Purpose:** Provide the authenticated landing page after login.

```text
URL:      /home/
Name:     home
View:     authApp.views.home
Template: authApp/templates/home.html
Access:   Authenticated users only
Method:   GET
Success:  Renders the dashboard shell and shared navigation
```

The access rule is applied with Django's decorator:

```python
from django.contrib.auth.decorators import login_required

@login_required
def home(request):
  return render(request, "home.html")
```

To add dashboard data, pass it as context and iterate over it in `home.html`:

```python
@login_required
def home(request):
  return render(request, "home.html", {
    "account": request.user,
  })
```

```html
<h1>Welcome, {{ account.username }}</h1>
<p>Account type: {{ account.user_type }}</p>
```

[Back to Contents](#contents)

### 4. Profile Page

**Purpose:** Display the signed-in user's account and profile information.

```text
URL:      /profile/
Name:     profile
View:     authApp.views.profile
Template: authApp/templates/profile.html
Data:     request.user, request.user.profile
Action:   Links to updateProfile
```

The current template reads the authenticated user through Django's auth context processor:

```html
<h4>@{{ request.user.username }}</h4>
<p>{{ request.user.email }}</p>
<p>{{ request.user.user_type }}</p>
<p>{{ request.user.profile.fullName }}</p>
<p>{{ request.user.profile.phone }}</p>

{% if request.user.profile.profilePhoto %}
<img src="{{ request.user.profile.profilePhoto.url }}" alt="Profile image" />
{% endif %}

<a href="{% url 'updateProfile' %}">Update Profile</a>
```

The related profile is created during registration, so the `OneToOneField` relationship can be accessed as `request.user.profile`.

[Back to Contents](#contents)

### 5. Update Profile Page

**Purpose:** Edit the profile fields and upload an optional profile photo.

```text
URL:      /updateProfile/
Name:     updateProfile
View:     authApp.views.updateProfile
Template: authApp/templates/updateProfile.html
Access:   Intended for authenticated users
Method:   GET displays the bound form; POST validates and saves it
Success:  Redirects to profile
Failure:  Re-renders the form with errors
```

The form must use multipart encoding because it accepts an image:

```html
<form method="post" enctype="multipart/form-data">
  {% csrf_token %} {{ form.as_p }}
  <button type="submit">Update Profile</button>
</form>
```

The view binds both normal POST data and uploaded files to the existing profile:

```python
def updateProfile(request):
  profile = request.user.profile

  if request.method == "POST":
    form = ProfileForm(request.POST, request.FILES, instance=profile)
    if form.is_valid():
      form.save()
      return redirect("profile")
  else:
    form = ProfileForm(instance=profile)

  return render(request, "updateProfile.html", {"form": form})
```

[Back to Contents](#contents)

### 6. Change Password Page

**Purpose:** Verify the current password and replace it with a new password.

```text
URL:      /changePassword/
Name:     changePassword
View:     authApp.views.changePassword
Template: authApp/templates/changePasswordPage.html
Access:   Authenticated users only
Method:   GET displays the form; POST verifies and updates the password
Success:  Keeps the session active and redirects to profile
Failure:  Re-renders the page with an error message
```

The expected field names are:

```html
<form method="post">
  {% csrf_token %}
  <input type="password" name="current_password" required />
  <input type="password" name="new_password" required />
  <input type="password" name="confirm_password" required />
  <button type="submit">Update Password</button>
</form>
```

The password is changed using Django's hashing API, never by storing plain text:

```python
if not request.user.check_password(current_password):
  messages.error(request, "Current password is incorrect.")
elif new_password != confirm_password:
  messages.error(request, "New passwords do not match.")
else:
  request.user.set_password(new_password)
  request.user.save()
  update_session_auth_hash(request, request.user)
  return redirect("profile")
```

[Back to Contents](#contents)

### 7. Logout Action

**Purpose:** End the current Django session and return the visitor to login.

```text
URL:      /logoutPage/
Name:     logoutPage
View:     authApp.views.logoutPage
Template: None; redirects to loginPage
Method:   GET in the current implementation
Result:   Calls Django logout and redirects to /
```

The current route and view are minimal:

```python
path("logoutPage/", logoutPage, name="logoutPage")

def logoutPage(request):
  logout(request)
  return redirect("loginPage")
```

The shared navigation exposes the action with a named URL:

```html
<a href="{% url 'logoutPage' %}">Logout</a>
```

For a production application, prefer a POST-only logout action to avoid state changes from a link request.

[Back to Contents](#contents)

## Django Tools Setup

This section explains the project-level Django tools that make the pages work. Apply them in this order: settings, models, forms, views, routes, migrations, admin, and media handling.

### Project Settings

The project uses the custom user model and the `authApp` application:

```python
# userAuth/settings.py
INSTALLED_APPS = [
  "django.contrib.admin",
  "django.contrib.auth",
  "django.contrib.contenttypes",
  "django.contrib.sessions",
  "django.contrib.messages",
  "django.contrib.staticfiles",
  "authApp",
]

AUTH_USER_MODEL = "authApp.CustomUserModel"
LOGIN_URL = "loginPage"
```

The authentication and message middleware are required for sessions, `request.user`, CSRF tokens, and `messages` to work:

```python
MIDDLEWARE = [
  "django.contrib.sessions.middleware.SessionMiddleware",
  "django.middleware.csrf.CsrfViewMiddleware",
  "django.contrib.auth.middleware.AuthenticationMiddleware",
  "django.contrib.messages.middleware.MessageMiddleware",
]
```

[Back to Contents](#contents)

### Models

`CustomUserModel` extends Django's user model, while `ProfileModel` stores optional personal details and the image path:

```python
from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUserModel(AbstractUser):
  USER_TYPES = [("Admin", "Admin"), ("Guest", "Guest")]
  user_type = models.CharField(
    max_length=100,
    choices=USER_TYPES,
    null=True,
    blank=True,
  )

class ProfileModel(models.Model):
  user = models.OneToOneField(
    CustomUserModel,
    on_delete=models.CASCADE,
    related_name="profile",
  )
  fullName = models.CharField(max_length=150, null=True)
  phone = models.CharField(max_length=15, null=True)
  profilePhoto = models.ImageField(upload_to="profile-photo/", null=True)
```

`on_delete=models.CASCADE` removes the profile when its user is deleted. The `related_name="profile"` enables `request.user.profile` in views and templates.

[Back to Contents](#contents)

### Forms

`ProfileForm` exposes only editable profile fields and automatically creates the corresponding HTML controls:

```python
from django import forms
from .models import ProfileModel

class ProfileForm(forms.ModelForm):
  class Meta:
    model = ProfileModel
    fields = ["fullName", "phone", "profilePhoto"]
```

Bind an existing model instance for editing, or omit `instance` when creating a new record:

```python
form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
if form.is_valid():
  form.save()
```

[Back to Contents](#contents)

### Views

Views connect HTTP requests to templates and Django services:

```python
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

@login_required
def home(request):
  return render(request, "home.html")
```

Use `request.method` to separate display and submit behavior:

```python
def example_page(request):
  if request.method == "POST":
    # Validate submitted fields, save data, and redirect after success.
    return redirect("home")

  return render(request, "example.html")
```

Use redirects after successful POST requests to prevent accidental resubmission when the browser refreshes.

[Back to Contents](#contents)

### URL Routing

The project router includes application routes at the root URL:

```python
# userAuth/urls.py
from django.urls import include, path

urlpatterns = [
  path("", include("authApp.urls")),
]
```

The application router maps paths to views and assigns stable names for templates:

```python
# authApp/urls.py
from django.urls import path
from authApp.views import home, loginPage, profile

urlpatterns = [
  path("", loginPage, name="loginPage"),
  path("home/", home, name="home"),
  path("profile/", profile, name="profile"),
]
```

Resolve a route in a template with `{% url 'home' %}` or in Python with `redirect("home")`.

[Back to Contents](#contents)

### Migrations

Migrations convert model definitions into database schema changes. Run them after installing dependencies and whenever models change:

```bash
python manage.py makemigrations authApp
python manage.py migrate
```

Inspect migration state and create an administrator with these management commands:

```bash
python manage.py showmigrations
python manage.py createsuperuser
```

Do not delete applied migration files from a shared project without coordinating a schema migration strategy.

[Back to Contents](#contents)

### Admin Tool

The admin site is provided by Django at `/admin/`. Register models to manage them there:

```python
# authApp/admin.py
from django.contrib import admin
from .models import CustomUserModel, ProfileModel

admin.site.register(CustomUserModel)
admin.site.register(ProfileModel)
```

Start the server and sign in with the account created by `createsuperuser`:

```bash
python manage.py runserver
# Open http://127.0.0.1:8000/admin/
```

[Back to Contents](#contents)

### Static and Media Files

Static assets are served from `static/`, while uploaded profile photos are stored below `profile-photo/` under the media root. Development settings typically include:

```python
# userAuth/settings.py
STATIC_URL = "static/"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "profile-photo"
```

The project URL configuration serves media files during development:

```python
# userAuth/urls.py
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
  # admin and application routes...
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

This development helper is not a replacement for a production web server or object storage service.

[Back to Contents](#contents)

## Context Data

The dashboard currently renders without an explicit context dictionary. A view can pass model data and forms to a template like this:

```python
# authApp/views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def profile(request):
		return render(request, "profile.html", {
				"profile": request.user.profile,
				"account": request.user,
		})
```

Read that context in the template:

```html
<h1>{{ account.username }}</h1>
<p>{{ profile.fullName }}</p>
<p>{{ profile.phone }}</p>
{% if profile.profilePhoto %}
<img src="{{ profile.profilePhoto.url }}" alt="Profile photo" />
{% endif %}
```

The existing `updateProfile` view passes the `ProfileForm` instance as `form`:

```html
<form method="post" enctype="multipart/form-data">
  {% csrf_token %} {{ form }}
  <button type="submit">Update profile</button>
</form>
```

[Back to Contents](#contents)

## Navigation Page

Routes are defined in `authApp/urls.py` and included at the project root. Use Django URL names in templates instead of hard-coded paths:

| URL name         | Path               | Purpose                     |
| ---------------- | ------------------ | --------------------------- |
| `loginPage`      | `/`                | Sign in                     |
| `registerPage`   | `/registerPage/`   | Create an account           |
| `logoutPage`     | `/logoutPage/`     | End the session             |
| `home`           | `/home/`           | Authenticated dashboard     |
| `profile`        | `/profile/`        | View the current profile    |
| `updateProfile`  | `/updateProfile/`  | Edit profile data           |
| `changePassword` | `/changePassword/` | Change the current password |
| Django admin     | `/admin/`          | Administrative interface    |

Example named navigation links:

```html
<a href="{% url 'home' %}">Dashboard</a>
<a href="{% url 'profile' %}">Profile</a>
<a href="{% url 'changePassword' %}">Change password</a>
<a href="{% url 'logoutPage' %}">Log out</a>
```

Example route declaration:

```python
from django.urls import path
from authApp.views import home

urlpatterns = [
		path("home/", home, name="home"),
]
```

[Back to Contents](#contents)

## Usage

1. Open `/registerPage/` and submit a username, email, user type, and matching passwords.
2. Open `/` and sign in with the new username and password.
3. Follow the navigation menu to `/profile/` or `/updateProfile/` to manage profile details.
4. Use `/changePassword/` to update the password without losing the current session.
5. Use `/logoutPage/` to end the authenticated session.

Example request flow:

```text
GET  /registerPage/       -> registration form
POST /registerPage/       -> create user and profile
POST /                    -> authenticate and redirect to /home/
GET  /updateProfile/      -> profile form
POST /updateProfile/      -> save profile fields and optional photo
GET  /logoutPage/         -> redirect to /
```

[Back to Contents](#contents)

## Related Alternatives

These are useful production enhancements but are not currently implemented:

- Email-based login, email verification, and password-reset links.
- Django's class-based auth views or a dedicated API using Django REST Framework.
- PostgreSQL or another managed database instead of SQLite.
- Role- and permission-based authorization instead of exposing a selectable `Admin` user type during public registration.
- Automated tests for registration, authentication, permissions, file uploads, and password changes.
- Object storage for media files, plus image size/type validation and malware scanning.
- Secure production settings, HTTPS enforcement, secure cookies, rate limiting, and structured logging.
- Docker, CI checks, dependency scanning, and a production WSGI/ASGI deployment.

[Back to Contents](#contents)

## License

This project is released under the MIT License. See [LICENSE](LICENSE) for the full text.

[Back to Contents](#contents)

## Contact

**Project maintainer:** Mehedi Alam  
**Email:** Not published in this repository  
**Project:** [github.com/MehediAlam49/userAuthentication](https://github.com/MehediAlam49/userAuthentication)

[Back to Contents](#contents)
