# Sticky Notes Application

## Description

This is a Django web application that allows users to create, view, 
edit and delete sticky notes.

## Requirements

- Python 3.14
- Django 6.1.2

## Installation

1. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment.

   Windows PowerShell:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. Set the Django secret key.

   Windows PowerShell:

   ```powershell
   $env:DJANGO_SECRET_KEY = (python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
   ```

4. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

## Database Setup

Run the following command to apply the database migrations:

```bash
python manage.py migrate
```

## Run the Application

Start the Django development server:

```bash
python manage.py runserver
```

Open the following address in your browser:

http://127.0.0.1:8000/

## Running Tests

Run the following command to execute the application tests:

```bash
python manage.py test notes
```

