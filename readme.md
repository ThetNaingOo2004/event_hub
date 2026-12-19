# EventHub Backend Service

RESTful backend API for the **EventHub** tech conference and webinar management platform, built with **Django 5.x** and **Django REST Framework (DRF)**. Designed to serve mobile (iOS/Android) and React frontends via structured JSON endpoints.

## Features

- **Email-Based Custom Authentication:** Subclasses `AbstractUser` (`CustomUser`) with `email` as the unique login identifier (`USERNAME_FIELD = 'email'`), configured via `AUTH_USER_MODEL`.
- **Database Indexing & Schema Design:** Indexed lookup fields (`db_index=True`) on `email`, `slug`, `title`, `price`, `start_date`, and `is_active`.
- **ORM Performance Optimization:** Custom `EventManager` / `EventQuerySet` eliminates N+1 query bottlenecks using `select_related('category', 'organizer')` (SQL `INNER JOIN`) and `prefetch_related('attendees')`.
- **Advanced ORM Lookups:**
  - `Q` objects: Filter events where `price < $50.00` OR `category.slug == 'webdev'`.
  - `F` expressions & `Count`: Filter events where registered attendees exceed `max_capacity`.
- **RESTful API with DRF:** Full CRUD endpoints via `ModelViewSet`, nested read details, request validation, filtering (`django-filter`), search, and ordering.

## Tech Stack

- **Language:** Python 3.10+
- **Framework:** Django 5.x, Django REST Framework
- **Filtering:** `django-filter`
- **Database:** SQLite (default development DB)
- **API Testing:** Postman

## Project Structure

```text
eventhub_backend/
├── eventhub_project/
│   ├── settings.py
│   └── urls.py
├── events/
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
├── EventHub_API_Tests.postman_collection.json
├── requirements.txt
├── manage.py
└── README.md
```

## Setup & Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/<repo-name>.git
   cd <repo-name>
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv

   # macOS / Linux
   source venv/bin/activate

   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser (email-based)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://127.0.0.1:8000/api/`.

## API Endpoints

### Categories

| Method | Endpoint | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/categories/` | List all categories | `200 OK` |
| `POST` | `/api/categories/` | Create a new category | `201 Created`, `400 Bad Request` |
| `GET` | `/api/categories/{id}/` | Retrieve a category | `200 OK`, `404 Not Found` |
| `PUT` / `PATCH` | `/api/categories/{id}/` | Update a category | `200 OK`, `400 Bad Request`, `404 Not Found` |
| `DELETE` | `/api/categories/{id}/` | Delete a category | `204 No Content`, `404 Not Found` |

### Events

| Method | Endpoint | Description | Status Codes |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/events/` | List all events (supports filter, search, ordering) | `200 OK` |
| `POST` | `/api/events/` | Create a new event | `201 Created`, `400 Bad Request` |
| `GET` | `/api/events/{id}/` | Retrieve event details | `200 OK`, `404 Not Found` |
| `PUT` / `PATCH` | `/api/events/{id}/` | Update an event | `200 OK`, `400 Bad Request`, `404 Not Found` |
| `DELETE` | `/api/events/{id}/` | Delete an event | `204 No Content`, `404 Not Found` |
| `GET` | `/api/events/active/` | Active events with optimized category, organizer & attendee queries | `200 OK` |
| `GET` | `/api/events/affordable-or-webdev/` | Events with `price < $50.00` OR `category__slug='webdev'` (`Q` object) | `200 OK` |
| `GET` | `/api/events/over-capacity/` | Events where attendee count exceeds `max_capacity` (`F` expression) | `200 OK` |

### Query Parameters

- **Filter:** `/api/events/?category__slug=webdev&is_active=true`
- **Search:** `/api/events/?search=django`
- **Order:** `/api/events/?ordering=price` or `/api/events/?ordering=-start_date`

## API Testing (Postman)

Import `EventHub_API_Tests.postman_collection.json` into Postman to run the full test suite covering CRUD operations, custom ORM endpoints, and status code verification (`200 OK`, `201 Created`, `204 No Content`, `400 Bad Request`, and `404 Not Found`).
