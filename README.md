# Planventure

A travel planning application that helps users create trips,
manage destinations, and share itineraries with friends.

## Tech Stack

- **Backend:** Python, Flask, SQLAlchemy
- **Frontend:** React, Tailwind CSS
- **Database:** SQLite (dev) / PostgreSQL (prod)

## Getting Started

### Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- Git

### Installation

1. Clone the repository:

```bash
   git clone https://github.com/YOUR_USERNAME/planventure.git
   cd planventure
```

2. Set up the backend:

```bash
   pip install -r requirements.txt
```

3. Set up the frontend:

```bash
   cd frontend
   npm install
```

4. Run the development server:

```bash
   flask run --debug
```

## Project Structure

| Folder      | Purpose                    |
| ----------- | -------------------------- |
| `/backend`  | Flask REST API             |
| `/frontend` | React application          |
| `/tests`    | Automated tests            |
| `/docs`     | Documentation              |
| `/scripts`  | Utility scripts            |
| `/data`     | Migrations and sample data |

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes and add tests
3. Commit: `git commit -m "feat: your feature description"`
4. Push: `git push origin feature/your-feature`
5. Open a Pull Request

## License

MIT
