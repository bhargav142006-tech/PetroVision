# PetroVision – Petroleum Market Analysis & Price Prediction

PetroVision is a web-based petroleum market analysis application developed using Python, Flask, and MySQL. It provides information about petroleum products, market prices, manufacturing processes, price comparisons, and market analysis.

## 🚀 Features

- **Dashboard:** Overview of petroleum market information.
- **Product Management:** Add, view, edit, search, and manage petroleum products.
- **Manufacturing Process:** Explore petroleum product processing information.
- **India Market:** View Indian petroleum market information.
- **Global Market:** Explore global petroleum market prices.
- **Price Comparison:** Compare petroleum product prices.
- **Market Analysis:** Analyze petroleum market data.
- **Price Prediction:** Explore petroleum price prediction.
- **Historical Reports:** View historical market information.
- **User Authentication:** User registration and login.
- **Admin Dashboard:** Manage users and administrative activities.
- **Notifications:** View application notifications.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Database management |
| HTML5 | Web page structure |
| CSS3 | Styling and design |
| JavaScript | Frontend interactivity |
| Chart.js | Data visualization |
| Bootstrap (if used) | Responsive interface |

## 📁 Project Structure

```text
PetroVision/
│
├── app.py
├── config.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── static/
│   ├── css/
│   │   ├── style.css
│   │   └── style_backup.css
│   └── js/
│       └── script.js
│
└── templates/
    ├── index.html
    ├── login.html
    ├── register.html
    ├── products.html
    ├── global_market.html
    ├── india-market.html
    ├── analysis.html
    ├── prediction.html
    ├── reports.html
    └── ...
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/bhargav142006-tech/PetroVision.git
```

### 2. Navigate to the project folder

```bash
cd PetroVision
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root directory.

Add the following variables with your own local configuration:

```env
FLASK_SECRET_KEY=your_secret_key
FLASK_ENV=development

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=petrovision

EIA_API_KEY=your_api_key
```

Never upload your `.env` file or expose passwords and API keys publicly.

### 7. Configure MySQL

- Start MySQL using XAMPP or your installed MySQL server.
- Create the `petrovision` database.
- Import or create the database tables required by the application.

### 8. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## 🔐 Security

- Environment variables are used for sensitive configuration.
- `.env` is excluded from Git tracking.
- User authentication is implemented.
- CSRF protection is configured.

## 👨‍💻 Developer

**GitHub:** [bhargav142006-tech](https://github.com/bhargav142006-tech)

**Project Repository:** [PetroVision](https://github.com/bhargav142006-tech/PetroVision)

## 📌 Project Status

Development and deployment preparation are ongoing. Features and documentation may be updated as the project evolves.
## Screenshots

![PetroVision - All 16 Screens](screenshots/Dashboard.png)