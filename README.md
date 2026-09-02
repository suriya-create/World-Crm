<img src="https://github.com/user-attachments/assets/5ae37053-dc91-4be4-856b-b86978c2ba50"
     alt="WorldCRM CRM Banner"
     width="100%">

# 🚀 WorldCRM — Customer Relationship Management System

> **Smart CRM. Simple Workflow. Better Growth.**

**WorldCRM** is a modern Customer Relationship Management (CRM) web application inspired by professional SaaS platforms such as Zoho CRM. It is designed to help businesses manage customers, sales activities, inventory, support, reports, analytics, projects, and integrations from a centralized platform.

---

## 🔗 Project Links

🌐 **Website:** [View WorldCRM →](https://world-crm.vercel.app/)

💻 **GitHub:** [View Source Code →](https://github.com/suriya-create/World-Crm)

---

## 📌 Project Overview

WorldCRM provides a centralized workspace for managing business relationships and daily CRM operations.

The platform focuses on:

* 👥 Customer & Contact Management
* 💼 Sales Management
* 📊 Reports & Analytics
* 📋 Workqueue Management
* 📅 Activities & Tasks
* 📦 Inventory Management
* 🎧 Customer Support
* 🔗 Third-Party Integrations
* 🛠️ Services Management
* 📁 Project Management
* 👨‍💼 CRM Teamspace

The interface is designed with a clean, professional SaaS experience and optimized for desktop and laptop screens.

---

## ✨ Key Features

### 🏠 Home Dashboard

* Centralized CRM overview
* Quick access to major modules
* Business activity summary
* Modern SaaS-style interface

### 👥 Customer Management

* Manage customer information
* Contact management
* Customer relationship tracking
* Organized CRM records

### 💰 Sales

* Sales workflow management
* Lead and opportunity tracking
* Sales activities
* Business pipeline organization

### 📊 Reports & Analytics

* Business reports
* Performance tracking
* Data visualization
* Analytical insights

### 📋 Workqueue

* Manage pending activities
* Organize workflow
* Track assigned work
* Improve productivity

### 📅 Activities

* Tasks
* Calls
* Meetings
* Follow-ups
* Activity tracking

### 📦 Inventory

* Product management
* Inventory tracking
* Sales-related product information
* Organized inventory workflow

### 🎧 Support

* Customer support management
* Support activities
* Customer issue tracking
* Service workflow

### 🔗 Integrations

* Integration management
* External service connectivity
* Centralized application ecosystem

### 🛠️ Services

* Service management
* Customer service workflow
* Service-related records

### 📁 Projects

* Project management
* Project tracking
* Task organization
* Team workflow

### 👨‍💼 CRM Teamspace

* Team-oriented workspace
* Centralized collaboration
* CRM team management

---

## 🧩 Main Modules

```text
WorldCRM
│
├── 🏠 Home
├── 📊 Reports
├── 📈 Analytics
├── 📋 My Requests
├── 👨‍💼 CRM Teamspace
├── 🔍 Search
├── 📑 Workqueue
│
├── 💼 Sales
│   ├── Leads
│   ├── Contacts
│   ├── Accounts
│   └── Opportunities
│
├── 📅 Activities
├── 📦 Inventory
├── 🎧 Support
├── 🔗 Integrations
├── 🛠️ Services
└── 📁 Projects
```

---

## 🛠️ Technologies Used

### Frontend

* HTML5
* CSS3
* JavaScript
* Bootstrap
* Responsive Web Design

### Backend

* Python
* Django

### Database

* MySQL

### Development Tools

* Git
* GitHub
* Visual Studio Code

---

## 🎨 UI/UX

WorldCRM follows a modern SaaS design approach inspired by enterprise CRM products.

### Design Highlights

* Clean dashboard interface
* Professional navigation system
* Modular CRM layout
* Consistent typography
* Cards and data sections
* Clear visual hierarchy
* User-friendly workflows
* Professional CRM-style components

### Brand Colors

| Color     | Hex       |
| --------- | --------- |
| 🔴 Red    | `#E42527` |
| 🟢 Green  | `#049949` |
| 🔵 Blue   | `#236DB4` |
| 🟡 Yellow | `#F9B21D` |

---

## 📱 Responsive Design

The frontend is designed to provide a consistent experience across modern laptop and desktop screen sizes.

> **Note:** The current project presentation is primarily optimized for laptop and computer/desktop screens. Mobile responsiveness is not currently the primary supported layout.

---

## 📂 Project Structure

```text
world-crm/
│
├── pages/
│   ├── templates/
│   │   └── pages/
│   │       ├── home.html
│   │       └── ...
│   │
│   ├── static/
│   │   └── pages/
│   │       ├── css/
│   │       ├── js/
│   │       └── images/
│   │
│   └── ...
│
├── manage.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Suriya-create/world-crm.git
```

### 2. Navigate to the Project

```bash
cd world-crm
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / macOS

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure Database

Configure your MySQL database settings in Django's settings file.

Example:

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "worldcrm",
        "USER": "root",
        "PASSWORD": "your_password",
        "HOST": "localhost",
        "PORT": "3306",
    }
}
```

### 7. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 8. Start the Development Server

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

---

## 🔐 Environment Variables

For production, sensitive credentials should be stored using environment variables rather than directly inside the Django settings.

Example:

```env
SECRET_KEY=your_secret_key
DEBUG=False

DB_NAME=worldcrm
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
```

---

## 🎯 Project Goals

WorldCRM was developed to demonstrate practical skills in:

* Full-stack web development
* Django application development
* MySQL database integration
* CRM system architecture
* Frontend UI development
* Business workflow design
* SaaS product design
* Git & GitHub version control

---

## 🚀 Future Enhancements

Planned improvements may include:

* 📱 Complete mobile-responsive interface
* 🔐 Advanced authentication & authorization
* 👥 Role-based access control
* 📊 Advanced analytics dashboards
* 🤖 AI-powered CRM assistance
* 📧 Email integration
* 🔔 Real-time notifications
* 📈 Advanced sales pipeline
* 🔗 More third-party integrations
* ☁️ Cloud deployment

---

## 👨‍💻 Developer

### K. Suriya

**Software Developer | Web Developer | UI/UX Designer**

* 🌐 Portfolio: [Suriya Portfolio](https://suriya-create.github.io/Portfolio-Website)
* 💻 GitHub: [Suriya-create](https://github.com/Suriya-create)
* 🔗 LinkedIn: [Suriya K](https://www.linkedin.com/in/suriya-k1/)

---

## ⭐ Project Highlights

```text
✓ Modern CRM Interface
✓ Zoho-inspired SaaS Experience
✓ Django Backend
✓ MySQL Database
✓ Sales Management
✓ Customer Management
✓ Reports & Analytics
✓ Inventory Management
✓ Support Management
✓ Project Management
✓ CRM Teamspace
✓ Git & GitHub
```

---

## 📄 License

This project is developed for **learning, portfolio, and demonstration purposes**.

---

⭐ **If you find this project useful, consider giving the repository a star!**

**WorldCRM — Smart CRM. Simple Workflow. Better Growth.**
