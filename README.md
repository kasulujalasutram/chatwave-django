# WAVE — Django Full Stack Chat App

Real-time two-person chat built with proper Python full stack:
**Django + Django REST Framework + Django Channels + SQLite**

---

## 📁 Project Structure

```
django_chat/
├── manage.py                    # Django entry point
├── requirements.txt             # Dependencies
│
├── chat_project/                # Django PROJECT (config)
│   ├── settings.py              #   All settings (DB, Channels, DRF, apps)
│   ├── urls.py                  #   Root URL router
│   └── asgi.py                  #   ASGI config (HTTP + WebSocket)
│
├── chat/                        # Django APP (business logic)
│   ├── models.py                #   Message model → SQLite table
│   ├── consumers.py             #   WebSocket consumer (Django Channels)
│   ├── routing.py               #   WebSocket URL routes
│   ├── views.py                 #   Django HTML view
│   ├── urls.py                  #   HTML URL routes
│   ├── api_views.py             #   DRF REST API views + serializer
│   ├── api_urls.py              #   REST API URL routes
│   ├── online_store.py          #   In-memory online-user registry
│   └── admin.py                 #   Django Admin config
│
└── templates/
    └── chat/
        └── index.html           # Frontend (HTML + CSS + JS)
```

---

## 🛠️ Tech Stack

| Layer          | Technology                    | Role                                  |
|----------------|-------------------------------|---------------------------------------|
| Web framework  | **Django 4.2**                | URL routing, ORM, templates, admin    |
| REST API       | **Django REST Framework**     | JSON endpoints for messages & users   |
| Real-time      | **Django Channels 4**         | WebSocket consumer + group broadcast  |
| Database       | **SQLite** (via Django ORM)   | Persistent message storage            |
| ASGI server    | **Daphne**                    | Serves both HTTP & WebSocket          |
| Frontend       | HTML + CSS + Vanilla JS       | Chat UI, served by Django template    |

---

## 🚀 Setup & Run

### 1. Install dependencies
```bash
cd django_chat
pip install -r requirements.txt
```

### 2. Run migrations (creates SQLite DB + Message table)
```bash
python manage.py migrate
```

### 3. (Optional) Create a superuser for Django Admin
```bash
python manage.py createsuperuser
```

### 4. Start the server with Daphne (supports WebSockets)
```bash
daphne -p 8000 chat_project.asgi:application
```

### 5. Open two browser windows
- http://localhost:8000  ← User A
- http://localhost:8000  ← User B
- Enter different usernames → start chatting!

---

## 🔌 REST API Endpoints

| Method | URL               | Description               |
|--------|-------------------|---------------------------|
| GET    | `/api/messages/`  | Last 50 messages (JSON)   |
| POST   | `/api/messages/`  | Save a message            |
| GET    | `/api/online/`    | Currently online users    |

### Example API calls
```bash
# Get messages
curl http://localhost:8000/api/messages/

# Post a message
curl -X POST http://localhost:8000/api/messages/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","content":"Hello from curl!"}'

# Online users
curl http://localhost:8000/api/online/
```

---

## 🌐 WebSocket URL
```
ws://localhost:8000/ws/chat/{username}/
```

---

## 🗄️ Django Admin
Visit `http://localhost:8000/admin/` to browse all stored messages.

---

## 🔄 How It Works

```
Browser A                 Django Server              Browser B
   |                           |                          |
   |── WebSocket connect ──►   |                          |
   |                    group_add("chat_room")            |
   |◄── message history ───    |                          |
   |                           |   ◄── WebSocket connect ─|
   |                    group_add("chat_room")            |
   |                           |   ─── message history ──►|
   |                           |                          |
   |── send message ────────►  |                          |
   |              save to SQLite (ORM)                    |
   |              group_send("chat_room")                 |
   |◄── broadcast ─────────    |   ──── broadcast ───────►|
```
