# 🎉 Event Finder – Discover Events Near You

## 📌 Project Overview

Event Finder is a web-based application developed using Python and Flask that helps users discover upcoming events in different cities across India.

The application integrates with the Ticketmaster Discovery API to fetch real-time event information and displays details such as event names, locations, venues, dates, and timings.

Users can create an account, log in, explore events, filter events by city and date, and access ticket booking links.

## 🚀 Features

- **User Authentication:** User registration, login, and logout functionality.
- **Event Discovery:** Fetches event information using the Ticketmaster API.
- **City-Based Search:** Find events by entering a city name.
- **Date Filters:** Filter events based on:
  - Today's Events
  - Next 7 Days
  - Next 14 Days
- **Event Details:** Displays event name, city, venue, date, and time.
- **Ticket Booking:** Provides direct links to Ticketmaster event pages.
- **Dynamic Data:** Uses Pandas to process and organize API response data.

## 🛠️ Technologies Used

### Frontend
- HTML5
- CSS3

### Backend
- Python
- Flask
- Flask-Login

### Data Processing
- Pandas

### API Integration
- Ticketmaster Discovery API
- Requests Library

### Tools
- Visual Studio Code
- Git
- GitHub

## 📂 Project Structure

```text
Event-Finder/
│
├── app.py
│
├── templates/
│   ├── index.html
│   ├── login.html
│   └── signup.html
│
├── static/
│   └── css/
│       └── style.css
│
├── requirements.txt
│
├── .env
├── .gitignore
│
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd Event-Finder
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure API Key

Create a `.env` file and add your Ticketmaster API key:

```env
TICKETMASTER_API_KEY=your_api_key
```

Configure your Python application to read the key from the environment.

### 7. Run the Application

```bash
python app.py
```

### 8. Open in Browser

```text
http://127.0.0.1:5000/
```

## 📊 Data Source

This application uses the Ticketmaster Discovery API to retrieve event information.

The API provides:
- Event names
- Event dates and timings
- Venue information
- City details
- Ticket booking URLs

Pandas is used to convert API responses into structured DataFrames for easier data handling.

## 🔮 Future Enhancements

- Add more event categories.
- Implement advanced search functionality.
- Add database integration using MySQL.
- Improve user profile management.
- Add favorite events functionality.
- Implement password encryption and secure authentication.
- Add responsive design for mobile devices.

## 👩‍💻 Developed By

**Trividha Bellamkonda**

Aspiring Software Engineer | Python Full Stack Developer

## ⭐ Acknowledgement

Special thanks to Ticketmaster for providing the Discovery API to access event information.

If you find this project useful, don't forget to give it a ⭐!
