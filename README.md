# 🍳 Cooklistry Advanced

### Your Personal Recipe Organizer & Meal Planner

Cooklistry is a full-stack Django web application for organizing recipes, managing ingredients, planning weekly meals, and sharing cooking experiences through reviews and ratings.

Developed as an individual exam project for the **SoftUni Python Web — Django Advanced** course, it extends the original Django Basics application with authentication, authorization, a REST API, asynchronous tasks, automated testing, and production deployment.

**Live Demo:** <https://cooklistry.duckdns.org/>

**API Documentation:** [Swagger UI](https://cooklistry.duckdns.org/api/docs/)

**GitHub Repository:** [stoyanova-mariela/cooklistry_advanced](https://github.com/stoyanova-mariela/cooklistry_advanced)

------------------------------------------------------------------------

## Screenshots

The following screenshots demonstrate the main application features and user interface.

> **Screenshot paths:** The links below assume that the image files are stored in `docs/screenshots/` as PNG files. If your actual filenames or folder are different, update the paths to match them.

### Homepage

![Cooklistry homepage](docs/screenshots/homepage.png)

### Recipes and Ingredients

<details>
<summary>View recipe management screenshots</summary>

**Recipe List**

![Recipe list](docs/screenshots/recipe-list.png)

**Recipe Details**

![Recipe details](docs/screenshots/recipe-details.png)

**Add Recipe**

![Add recipe](docs/screenshots/add-recipe.png)

**Recipe Reviews**

![Recipe reviews](docs/screenshots/recipe-reviews.png)

**Serving Calculator**

![Serving calculator](docs/screenshots/serving-calculator.png)

**Categories**

![Categories](docs/screenshots/categories.png)

**Ingredients**

![Ingredients](docs/screenshots/ingredients.png)

</details>

### Meal Planning

<details>
<summary>View meal planning screenshots</summary>

**My Meal Plans**

![My meal plans](docs/screenshots/my-meal-plans.png)

**Meal Plan Details**

![Meal plan details](docs/screenshots/meal-plan-details.png)

</details>

### User Profiles

<details>
<summary>View profile management screenshots</summary>

**User Profile**

![User profile](docs/screenshots/user-profile.png)

**Edit Profile**

![Edit profile](docs/screenshots/edit-profile.png)

</details>

### Responsive Design

![Responsive design](docs/screenshots/responsive-design.png)

### Administration

![Django administration](docs/screenshots/administration.png)

### REST API

<details>
<summary>View API documentation and response screenshots</summary>

**Swagger UI**

![Swagger UI](docs/screenshots/swagger-ui.png)

**Recipe List API Response**

![Recipe list API response](docs/screenshots/recipe-list-api-response.png)

**Recipe Detail API Response**

![Recipe detail API response](docs/screenshots/recipe-detail-api-response.png)

</details>

------------------------------------------------------------------------

## Features

### Recipes and Ingredients

- Browse, filter, sort, create, update, and delete recipes, subject to access permissions.
- Upload optional recipe images with file validation.
- Store uploaded production images using Cloudinary.
- Organize recipes by category, preparation time, difficulty, and number of servings.
- Associate multiple ingredients with a recipe, including quantities and measurement units.
- Dynamically add and remove ingredients through inline formsets.
- Recalculate ingredient quantities interactively using the serving calculator without modifying the saved recipe.
- Manage the shared ingredient and category catalogues as a superuser.

### Meal Planning

- Create, view, update, and delete personal weekly meal plans.
- Associate multiple recipes with each plan.
- Select a Monday as the start of the week.
- Restrict access to meal plans to their owners through application views.

### User Accounts and Reviews

- Register, log in, and log out using Django authentication.
- Automatically create a user profile and assign the default user group upon account creation.
- Edit personal details, biography, profile picture, and favourite cuisine.
- Add ratings and reviews to recipes, with a maximum of one review per user per recipe.
- Edit and delete personal reviews.
- Display reviewer profile pictures alongside their reviews.
- Generate a welcome email asynchronously after successful registration.

### Additional Functionality

- Class-based views, reusable templates, and template inheritance.
- Custom form validation, inline ingredient formsets, and delete confirmation pages.
- Disabled form fields, including username and the meal plan creation date on edit.
- Custom template filters for group membership and time formatting.
- Custom 403, 404, and 500 error templates.
- Responsive Bootstrap interface and customized Django administration.
- Public read-only recipe API and interactive OpenAPI documentation.

------------------------------------------------------------------------

## Technology Stack

| Technology                           | Purpose                                                        |
|--------------------------------------|----------------------------------------------------------------|
| Python 3.11                          | Application programming language                               |
| Django 5.2                           | Web framework, ORM, forms, authentication and administration   |
| PostgreSQL 17                        | Relational database                                            |
| Django REST Framework                | Recipe REST API                                                |
| drf-spectacular                      | OpenAPI schema and Swagger UI                                  |
| Celery & Redis                       | Asynchronous task processing and message broker/result backend |
| HTML5, CSS3, Bootstrap 5, JavaScript | Responsive interface and serving calculator                    |
| Django Template Language             | Dynamic templates and custom filters                           |
| Cloudinary                           | Production media storage                                       |
| Docker & Docker Compose              | Containerized application services                             |
| Gunicorn & Nginx                     | WSGI server and reverse proxy                                  |
| AWS EC2, DuckDNS, Let’s Encrypt      | Production hosting, domain and HTTPS                           |
| Git & GitHub                         | Version control and source code hosting                        |

See `requirements.txt` for the pinned Python dependencies.

------------------------------------------------------------------------

## Project Structure

| Django app    | Responsibility                                                                       |
|---------------|--------------------------------------------------------------------------------------|
| `accounts`    | Registration, authentication, user profiles, group assignment and welcome email task |
| `recipes`     | Recipes, categories, ingredient formsets and REST API                                |
| `ingredients` | Shared ingredient catalogue and measurement units                                    |
| `meal_plans`  | Personal weekly meal plans                                                           |
| `reviews`     | Recipe ratings and reviews                                                           |

``` text
cooklistry_advanced/
├── accounts/
├── cooklistry_advanced/       # Settings, URLs, WSGI and Celery configuration
├── docs/                      # Project documentation and screenshots
├── ingredients/
├── meal_plans/
├── recipes/
├── reviews/
├── templates/                 # Shared and application HTML templates
├── .env.example
├── Dockerfile
├── compose.yaml
├── compose.production.yaml
├── nginx.conf
├── nginx.production.conf
├── schema.yaml                # OpenAPI specification
├── manage.py
├── requirements.txt
└── README.md
```

## Database Models & Relationships

The project defines seven application models and uses Django’s built-in `User` model.

| Model              | Purpose and relationships                                                                  |
|--------------------|--------------------------------------------------------------------------------------------|
| `Profile`          | One-to-one relationship with `User`; additional personal information                       |
| `Category`         | Recipe classification                                                                      |
| `Ingredient`       | Reusable ingredient with measurement unit and allergen information                         |
| `Recipe`           | Foreign keys to owner (`User`) and `Category`; many-to-many relationship with `Ingredient` |
| `RecipeIngredient` | Explicit through model connecting recipes and ingredients with quantity and unit           |
| `MealPlan`         | Foreign key to owner (`User`); many-to-many relationship with `Recipe`                     |
| `Review`           | Foreign keys to author (`User`) and `Recipe`; rating and comment                           |

``` mermaid
erDiagram
    USER ||--|| PROFILE : has
    USER o|--o{ RECIPE : owns
    CATEGORY ||--o{ RECIPE : classifies
    RECIPE ||--o{ RECIPE_INGREDIENT : contains
    INGREDIENT ||--o{ RECIPE_INGREDIENT : used_in
    USER ||--o{ MEAL_PLAN : owns
    MEAL_PLAN }o--o{ RECIPE : includes
    USER ||--o{ REVIEW : writes
    RECIPE ||--o{ REVIEW : receives
```

Unique database constraints prevent duplicate recipe–ingredient pairs and duplicate reviews by the same author for a recipe. Form and model validation handle additional business rules, such as positive preparation time and quantities, 1–100 servings, ratings from 1 to 5, and valid weekly meal plans.

Recipe image uploads and profile picture uploads are limited to 5 MB. Biography text is limited to 1,000 characters.

------------------------------------------------------------------------

## User Roles & Permissions

| Application action                                | Guest | Regular User | Recipe Editor | Superuser |
|---------------------------------------------------|-------|--------------|---------------|-----------|
| Browse public recipes, categories and ingredients | Yes   | Yes          | Yes           | Yes       |
| Access the read-only recipe API                   | Yes   | Yes          | Yes           | Yes       |
| Create recipes                                    | No    | Yes          | Yes           | Yes       |
| Edit/delete own recipes                           | No    | Yes          | Yes           | Yes       |
| Edit/delete other users’ recipes                  | No    | No           | Yes           | Yes       |
| Manage own meal plans and reviews                 | No    | Yes          | Yes           | Yes       |
| Manage categories and ingredients                 | No    | No           | No            | Yes       |
| Full Django administration                        | No    | No           | No            | Yes       |

The `Regular Users` and `Recipe Editors` groups are initialized through Django’s `post_migrate` signal. New users are assigned to `Regular Users` by default. A superuser can assign the editor role through Django admin.

The groups grant different Django model permissions, while application views enforce ownership and additional access rules. Django administration permissions are separate from frontend ownership rules.

------------------------------------------------------------------------

## REST API

The public API exposes recipes through read-only class-based endpoints. No authentication is required for these endpoints.

| Method | Endpoint             | Description                                             |
|--------|----------------------|---------------------------------------------------------|
| GET    | `/api/recipes/`      | List recipes                                            |
| GET    | `/api/recipes/<id>/` | Retrieve an individual recipe; returns 404 if not found |
| GET    | `/api/schema/`       | OpenAPI schema                                          |
| GET    | `/api/docs/`         | Interactive Swagger UI                                  |

**Live API Documentation:** [Swagger UI](https://cooklistry.duckdns.org/api/docs/)

The generated OpenAPI specification is available in the repository: [schema.yaml](schema.yaml).

To export or update the local schema:

``` bash
python manage.py spectacular --file schema.yaml --validate
```

------------------------------------------------------------------------

## Asynchronous Processing

Registration saves the new account in a database transaction and schedules `accounts.tasks.send_welcome_email` after the transaction commits.

Redis delivers the task to a separate Celery worker, allowing the HTTP request to complete without waiting for email generation.

``` mermaid
flowchart LR
    A[Registration] --> B[PostgreSQL commit]
    B --> C[Redis broker]
    C --> D[Celery worker]
    D --> E[Welcome email output]
```

The project currently uses Django’s console email backend. Welcome emails are generated in worker logs for demonstration; they are not delivered to real inboxes. SMTP delivery is not configured.

------------------------------------------------------------------------

## Local Installation & Setup

### Option A — Docker Compose (recommended)

Prerequisites: Git, Docker Engine or Docker Desktop, and Docker Compose v2.

Clone the repository:

``` bash
git clone https://github.com/stoyanova-mariela/cooklistry_advanced.git
cd cooklistry_advanced
```

Copy the environment template.

**Windows (PowerShell):**

``` powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

``` bash
cp .env.example .env
```

Set a strong database password and unique Django secret key in `.env`.

For a local HTTP setup, use:

``` dotenv
DJANGO_SECURE_SSL_REDIRECT=False
DJANGO_SECURE_HSTS_SECONDS=0
USE_CLOUDINARY=False
```

Docker Compose overrides the database and Redis host settings for its internal network.

Start the services:

``` bash
docker compose up -d --build
docker compose ps
```

The web service applies migrations and collects static files during startup. The default local Nginx address is <http://127.0.0.1:8080/>.

Create an administrator:

``` bash
docker compose exec web python manage.py createsuperuser
```

Stop the services without deleting the persistent data:

``` bash
docker compose down
```

Do not use `docker compose down -v` unless you deliberately intend to delete the associated named volumes and their data.

### Option B — Python Virtual Environment

Prerequisites: Python 3.11, Git, PostgreSQL, and a running Redis instance for asynchronous tasks.

Clone the repository as shown above, then create a virtual environment:

``` bash
python -m venv .venv
```

**Windows (PowerShell):**

``` powershell
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

``` bash
source .venv/bin/activate
```

Install dependencies:

``` bash
python -m pip install -r requirements.txt
```

Create an empty PostgreSQL database using pgAdmin or `psql`. For example:

``` sql
CREATE DATABASE cooklistry_advanced_db;
```

The configured database user must have the necessary database and schema privileges. Running the test suite also requires permission to create a test database.

Copy `.env.example` to `.env` and configure the local database, Redis connection, and Django settings.

Generate a secret key using:

``` bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Example development configuration (replace all placeholder values):

``` dotenv
DB_NAME=cooklistry_advanced_db
DB_USER=your_postgres_user_here
DB_PASSWORD=your_password_here
DB_HOST=localhost
DB_PORT=5432
DJANGO_SECRET_KEY=replace_with_generated_secret_key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DJANGO_CSRF_TRUSTED_ORIGINS=
DJANGO_SECURE_SSL_REDIRECT=False
DJANGO_SECURE_HSTS_SECONDS=0
DJANGO_BEHIND_PROXY=False
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0
USE_CLOUDINARY=False
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

Prepare the application and start Django:

``` bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

In a separate terminal with the virtual environment activated, start Celery. On Windows, use the solo pool for local development:

``` powershell
celery -A cooklistry_advanced worker --loglevel=info --pool=solo
```

On Linux / macOS:

``` bash
celery -A cooklistry_advanced worker --loglevel=info --concurrency=1
```

Redis must be running at the address configured in `.env` before registration tasks can be processed. On Windows, Redis can run through Docker or WSL.

------------------------------------------------------------------------

## Getting Started with an Empty Database

1.  Sign in as a superuser and create recipe categories and ingredients.
2.  Register a regular account, then log in to create recipes using the existing categories and ingredients.
3.  Create a weekly meal plan by selecting one or more recipes.
4.  View recipes, use the serving calculator, and add ratings and reviews.
5.  Assign the `Recipe Editors` group to a test account in Django admin to demonstrate the additional recipe permissions.

The groups are initialized automatically during migrations. No fixtures are required; the shared catalogue must be populated before recipes can be created.

------------------------------------------------------------------------

## Production Deployment

Cooklistry runs on an AWS EC2 Ubuntu server using Docker Compose, Gunicorn, Nginx, PostgreSQL, Redis, and Celery. DuckDNS provides the domain, Let’s Encrypt provides the HTTPS certificate, and Cloudinary stores uploaded production media.

``` mermaid
flowchart TD
    A[Browser / API client] -->|HTTPS| B[Nginx]
    B --> C[Gunicorn / Django]
    B --> S[Static files volume]
    C --> D[(PostgreSQL)]
    C --> E[(Redis)]
    E --> F[Celery worker]
    C --> G[Cloudinary media]
```

The production Compose override publishes HTTP and HTTPS and mounts the Let’s Encrypt certificate directories. The database, Redis and Gunicorn are not published directly to the host network. Named volumes persist database, Redis, static and local media data.

Before first deployment, configure the domain/DNS, AWS firewall rules, Docker Compose, valid TLS certificates at the paths expected by `nginx.production.conf`, and a private production `.env`.

Production environment settings include:

| Variable                                     | Production configuration         |
|----------------------------------------------|----------------------------------|
| `DJANGO_DEBUG`                               | `False`                          |
| `DJANGO_ALLOWED_HOSTS`                       | `cooklistry.duckdns.org`         |
| `DJANGO_CSRF_TRUSTED_ORIGINS`                | `https://cooklistry.duckdns.org` |
| `DJANGO_SECURE_SSL_REDIRECT`                 | `True`                           |
| `DJANGO_BEHIND_PROXY`                        | `True`                           |
| `DJANGO_SECURE_HSTS_SECONDS`                 | `86400`                          |
| `USE_CLOUDINARY`                             | `True`                           |
| Cloudinary credentials                       | Private configuration            |
| Database credentials and `DJANGO_SECRET_KEY` | Private, strong values           |

Deploy or update an already configured server:

``` bash
git pull --ff-only origin main
sudo docker compose -f compose.yaml -f compose.production.yaml up -d --build
sudo docker compose -f compose.yaml -f compose.production.yaml ps
```

For changes limited to the web application, rebuilding just the web service is possible; shared dependency, settings or Celery task changes may also require rebuilding the worker.

Certbot’s automatic renewal was tested using `certbot renew --dry-run`. An executable deploy hook validates and reloads Nginx after certificate renewal.

------------------------------------------------------------------------

## Security

- Authentication, password validators, CSRF protection, ownership checks and group-based permissions.
- Production HTTPS redirection, secure session/CSRF cookies, HSTS, clickjacking and content-type sniffing protection.
- Environment-based secrets, non-root application container user, and restricted database/Redis network exposure.
- Local and production Python dependency audits reported no known vulnerabilities on December 4, 2026 after updating packaging tools. This is a point-in-time dependency check, not a comprehensive security audit.
- HSTS subdomain inclusion and preload are intentionally disabled; these account for two remaining Django deployment-check warnings.

Never commit `.env`, private keys, credentials or database dumps. Use strong administrator passwords and restrict SSH access. Do not enable debug mode on a public production server.

------------------------------------------------------------------------

## Automated Testing

Run the test suite against a separately created test database:

``` bash
python manage.py check
python manage.py test
```

Or with Docker:

``` bash
docker compose exec web python manage.py test
```

The project currently contains **42 automated tests**. A local test run reported all 42 tests passing.

Tests cover application behaviour, authentication, permission checks, recipe image uploads and validation, review functionality, API responses, and Swagger/schema generation.

Additional deployment checks:

``` bash
sudo docker compose -f compose.yaml -f compose.production.yaml exec web python manage.py check --deploy

sudo docker compose -f compose.yaml -f compose.production.yaml exec web python -m pip check

sudo docker compose -f compose.yaml -f compose.production.yaml exec worker celery -A cooklistry_advanced inspect ping
```

------------------------------------------------------------------------

## Database Backup & Restore

PostgreSQL custom-format backups can be created from the production server. The following example restricts permissions before writing the file:

``` bash
mkdir -p "$HOME/backups"
chmod 700 "$HOME/backups"
umask 077
backup="$HOME/backups/cooklistry_$(date +%F_%H-%M-%S).dump"
sudo docker compose -f compose.yaml -f compose.production.yaml exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -Fc "$POSTGRES_DB"' > "$backup"
```

Check that `pg_dump` completed successfully and that the archive is readable before retaining it. Keep a protected copy outside the server.

An initial backup was successfully restored into an isolated PostgreSQL test database on December 4, 2026, including tables, data, sequences, indexes and constraints. The restored records were queried successfully. A newer backup was also created and copied off the server; its restore has not yet been tested.

Always test restoration in a separate database before attempting production recovery.

PostgreSQL dumps include database records and media references, but not the actual Cloudinary images, Redis data, environment files or TLS certificates. These need separate protection as appropriate.

------------------------------------------------------------------------

## Author & Credits

**Developed by:** Mariela Stoyanova

**Project:** Cooklistry Advanced — Personal Recipe Organizer & Meal Planner

**Course:** Python Web — Django Advanced, SoftUni (October 2026)

**Repository:** [stoyanova-mariela/cooklistry_advanced](https://github.com/stoyanova-mariela/cooklistry_advanced)

An individual educational project demonstrating Django application architecture, relational data modeling, authentication and authorization, class-based views, REST APIs, asynchronous processing, testing, and production deployment.
