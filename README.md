\# EventSpot – Event Ticket Booking System



EventSpot is a web-based event ticket booking application that allows users to explore upcoming events, view event details, book tickets, and manage their bookings.



\## Features



\### User Features

\- User registration and login.

\- JWT-based authentication.

\- Browse upcoming events.

\- Search events by name, venue, and category.

\- View event details and ticket prices.

\- Book multiple tickets.

\- Calculate total ticket amount.

\- View personal booking history.

\- Cancel confirmed bookings.

\- Automatically restore available seats after cancellation.



\### Admin Features

\- Manage events using Django Admin.

\- Add, update, and delete events.

\- Manage available event seats.



\## Technologies Used



\*\*Frontend\*\*

\- React.js

\- Vite

\- JavaScript

\- Tailwind CSS

\- Axios

\- React Router DOM



\*\*Backend\*\*

\- Python

\- Django

\- Django REST Framework

\- Django REST Framework Simple JWT



\*\*Database\*\*

\- SQLite



\## Project Structure



```text

Event-Ticket-Booking/

│

├── backend/

│   ├── accounts/

│   ├── events/

│   ├── bookings/

│   ├── config/

│   └── manage.py

│

├── frontend/

│   ├── src/

│   │   ├── api/

│   │   ├── pages/

│   │   ├── App.jsx

│   │   ├── AppRoutes.jsx

│   │   └── main.jsx

│   └── package.json

│

└── README.md

```



\## Installation and Setup



\### 1. Clone the Repository



```bash

git clone https://github.com/boyaompriya/Event-Ticket-Booking-System.git

cd Event-Ticket-Booking-System

```



\### 2. Backend Setup



```bash

cd backend

python -m venv venv

```



Activate the virtual environment on Windows:



```powershell

.\\venv\\Scripts\\Activate

```



Install dependencies:



```bash

pip install -r requirements.txt

```



Run migrations:



```bash

python manage.py migrate

```



Create an admin account:



```bash

python manage.py createsuperuser

```



Start the backend server:



```bash

python manage.py runserver

```



Backend URL: http://127.0.0.1:8000/



Admin URL: http://127.0.0.1:8000/admin/



\### 3. Frontend Setup



Open another terminal:



```bash

cd frontend

npm install

npm run dev

```



Frontend URL: http://localhost:5173/



\## API Endpoints



| Method | Endpoint | Description |

|---|---|---|

| POST | `/api/auth/register/` | Register a user |

| POST | `/api/auth/login/` | User login |

| GET | `/api/events/` | List upcoming events |

| GET | `/api/events/<id>/` | View event details |

| GET | `/api/bookings/` | View personal bookings |

| POST | `/api/bookings/` | Book tickets |

| POST | `/api/bookings/<id>/cancel/` | Cancel a booking |



Protected endpoints require JWT authentication.



\## Testing



Run backend tests:



```bash

python manage.py test

```



Run Django system checks:



```bash

python manage.py check

```



Build the frontend:



```bash

cd frontend

npm run build

```



\## Project Highlights



\- Secure user authentication using JWT.

\- Users can only view and manage their own bookings.

\- Ticket availability is updated after successful bookings.

\- Cancelled bookings restore the corresponding ticket quantity.

\- Prevents booking more tickets than are available.

\- Prevents cancellation after an event has started.



\## Developer



\*\*B. Ompriya\*\*



GitHub: https://github.com/boyaompriya





