# Library Management System

A full-stack library management system with Node.js backend and React frontend.

## Features

### Admin
- Add, update, delete books
- View all members
- View issued and returned books

### User
- Search books
- Issue books
- Return books
- View issue history

## Setup Instructions

### Prerequisites
- Node.js (v14 or higher)
- MySQL Server
- npm or yarn

### 1. Install MySQL
Download and install MySQL from https://dev.mysql.com/downloads/mysql/

During installation:
- Set root password (remember it)
- Create a database named `library_management`

### 2. Setup Database
Run the SQL script to create tables and insert sample data:
```bash
mysql -u root -p < database/library.sql
```

### 3. Configure Environment
Update `backend/.env` with your MySQL credentials:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=library_management
```

### 4. Install Dependencies

Backend:
```bash
cd backend
npm install
```

Frontend:
```bash
cd frontend
npm install
```

### 5. Start the Application

Start backend:
```bash
cd backend
npm start
```

Start frontend (in a new terminal):
```bash
cd frontend
npm start
```

### 6. Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000

## API Endpoints

### Books
- GET /api/books - Get all books
- GET /api/books/:id - Get book by ID
- POST /api/books - Add new book
- PUT /api/books/:id - Update book
- DELETE /api/books/:id - Delete book

### Members
- GET /api/members - Get all members
- GET /api/members/:id - Get member by ID
- POST /api/members - Add new member
- PUT /api/members/:id - Update member
- DELETE /api/members/:id - Delete member

### Issues
- GET /api/issues - Get all issues
- GET /api/issues/member/:member_id - Get issues by member
- POST /api/issues - Issue a book
- PUT /api/issues/:id/return - Return a book

## Troubleshooting

### Database Connection Issues
- Ensure MySQL is running
- Check credentials in `backend/.env`
- Verify database `library_management` exists

### Port Conflicts
- Backend runs on port 5000
- Frontend runs on port 3000
- Change ports in code if needed
