# College Django Project

A small Django-based school/college management project for managing users, students, exams, subjects, results, events, and notices.

## Features
- User accounts and profiles
- Student records with roll numbers and classes
- Exams, subjects and per-student results with grading
- Event and notice management
- Tailwind CSS integration (front-end tooling present via `package.json`)

## Quickstart (Windows - cmd.exe)
Prerequisites:
- Python 3.10+ (or 3.8+)
- Node.js + npm (for tailwind/build tasks)
- Git (optional)

1. Clone the repository

   git clone <repo-url>
   cd "College"

2. Create and activate a virtual environment

   python -m venv .venv
   .venv\Scripts\activate

3. Install Python dependencies

   If there is a `requirements.txt` file, run:

   pip install -r requirements.txt

   If not, install Django and common libs manually (example):

   pip install django pillow

4. Install frontend dependencies (for Tailwind)

   npm install

   Build assets (adjust according to the project's `package.json` scripts):

   npm run build
   # or for development
   npm run dev

5. Apply database migrations and create a superuser

   python manage.py migrate
   python manage.py createsuperuser

6. (Optional) Create initial profiles or seed data

   python manage.py create_profiles

7. Run the development server

   python manage.py runserver

8. Run tests

   python manage.py test

## Common commands
- `python manage.py makemigrations` - create migrations
- `python manage.py migrate` - apply migrations
- `python manage.py collectstatic` - collect static files for production
- `python manage.py createsuperuser` - create admin user
- `python manage.py test` - run test suite

## Notes
- Uploaded files live in the `media/` folder. Don't commit production uploads to the repository.
- Keep migrations committed; they represent the database schema history.

## Contributing
1. Fork the repository
2. Create a feature branch
3. Make changes, run tests
4. Open a pull request with a clear description


