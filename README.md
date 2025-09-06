# MyShop
A complete e-commerce website system built on Django, featuring core functionalities like user registration and login, product browsing, shopping cart management, and order processing.
-----
## Key Features
### User System

  * User registration and login
  * Personal profile management
  * Shipping address management (add, edit, delete, view)

### Product Management

  * Browse products by category
  * View product details
  * Search and filter products

### Shopping Cart System

  * Add products to the cart
  * Update product quantities
  * Remove items from the cart

### Order System

  * Create orders
  * View order details
  * Manage order status
  * Cancel orders

### Admin Functions

  * Product management
  * Order management
  * User management
  * Category management

-----

## Tech Stack

  * **Backend**: Python 3.8+, Django 5.2+
  * **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
  * **Database**: SQLite (default) / PostgreSQL / MySQL
  * **Deployment**: WSGI/ASGI compatible servers

-----

## Installation & Setup

### Prerequisites

  * Python 3.8 or higher
  * `pip` package manager

### Installation Steps

1.  Clone the repository

    ```bash
    git clone <project-url>
    cd myshop
    ```

2.  Create and activate a virtual environment

    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # macOS/Linux
    source venv/bin/activate
    ```

3.  Install dependencies

    ```bash
    pip install -r requirements.txt
    ```

4.  Run database migrations

    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

5.  Create a superuser (optional)

    ```bash
    python manage.py createsuperuser
    ```

6.  Run the development server

    ```bash
    python manage.py runserver
    ```

7.  Access the application

<!-- end list -->

  * Frontend: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
  * Admin Backend: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

-----

## Project Structure

```
myshop/
├── myshop/             # Main project config
│   ├── settings.py     # Project settings
│   ├── urls.py         # Main URL configuration
│   └── wsgi.py         # WSGI deployment config
├── shop/               # Main application
│   ├── models.py       # Data models
│   ├── views.py        # View functions
│   ├── forms.py        # Form definitions
│   ├── urls.py         # App-specific URL config
│   ├── admin.py        # Admin site configuration
│   ├── templates/      # HTML templates
│   └── migrations/     # Database migration files
├── manage.py           # Django management script
└── README.md           # Project documentation
```

-----

## Core Modules

### 1\. Homepage

  * Displays product categories
  * Features new products
  * Provides quick navigation

### 2\. Products

  * Product listing page with category filtering
  * Product detail page showing item info and related products
  * Manages product inventory

### 3\. User Authentication

  * User registration and login
  * Password validation (configurable strength)
  * User session management

### 4\. Shopping Cart

  * Adds items to the cart
  * Allows quantity adjustments
  * Calculates real-time total price
  * Removes items

### 5\. Order System

  * Selects shipping address
  * Confirms order details
  * Creates orders and deducts from inventory
  * Views order status

### 6\. Address Management

  * Adds new addresses
  * Sets a default address
  * Edits and deletes addresses

-----

## Testing

Run the test suite:

```bash
python manage.py test
```

-----

## Deployment

### Production Configuration

1.  Change `DEBUG = False` in **settings.py**
2.  Set `ALLOWED_HOSTS`
3.  Configure a production database
4.  Set a secure `SECRET_KEY`

### Static Files

```bash
python manage.py collectstatic
```

-----

## Database Design

### Key Models

  * **User**: Django's built-in user model
  * **Category**: Product categories
  * **Product**: Product information
  * **Address**: User shipping addresses
  * **Cart**: The shopping cart
  * **CartItem**: Items within the cart
  * **Order**: Order information
  * **OrderItem**: Items within an order

-----

## Custom Configuration

### Password Strength

You can adjust password validation rules in **settings.py**:

```python
AUTH_PASSWORD_VALIDATORS = [
    # Add or remove password validation rules
]
```

### Language and Time Zone

```python
LANGUAGE_CODE = 'zh-hans'   # Chinese
TIME_ZONE = 'Asia/Shanghai' # Shanghai time zone
```

-----

## Contributions

Feel free to submit issues and pull requests to improve this project.

## License

This project is for learning and reference purposes only.

## Help & Support

If you encounter issues, please check the following:

1.  Are all dependencies installed correctly?
2.  Have you run database migrations?
3.  Have you created the necessary initial data?
4.  Check the Django logs for detailed error messages.

-----

## Developer Information

  * **Project Type**: Django Web Application
  * **Development Date**: 2025
  * **Purpose**: A complete example for learning Django web development

-----

**Note**: This project is intended for learning. For production use, please implement security and performance optimizations based on your specific needs.
