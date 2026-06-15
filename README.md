# Django Blog

A fully-featured blog application built with Django.

## Features

This application has been significantly enhanced from its original version and now includes full user management and content authoring capabilities:

- **User Authentication:** Secure registration, login, and profile management.
- **Content Creation:** Authenticated users can create, edit, and delete their own blog posts.
- **Draft & Publish Workflow:** Save posts as drafts, edit them later, and publish when ready.
- **User Dashboard:** Dedicated "My Posts" workspace for users to manage their articles.
- **Authenticated Comments:** Users can comment on blog posts, with comments securely tied to user profiles.
- **Rich Text Editing:** Integration with Django Summernote for WYSIWYG editing.
- **Modern UI:** Styled using Django Crispy Forms with Bootstrap 5.
- **SEO & Discovery:** Built-in sitemaps and RSS feeds.
- **Pagination & Assets:** Efficient pagination and static assets management.

## Tech Stack
- Django 5.2
- SQLite (Default database)
- Bootstrap 5 (via `crispy-bootstrap5`)

## Setup & Installation

1. Clone the repository.
2. Create a virtual environment and activate it.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```
6. Start the development server:
   ```bash
   python manage.py runserver
   ```

## Deployment

How To Deploy Django App with Nginx, Gunicorn, PostgreSQL and Let’s Encrypt SSL on Ubuntu - https://djangocentral.com/deploy-django-with-nginx-gunicorn-postgresql-and-lets-encrypt-ssl-on-ubuntu/

## Contributors
Contributions are welcome, and they are greatly appreciated! Every little bit helps, and credit will always be given.<br/><br/>
