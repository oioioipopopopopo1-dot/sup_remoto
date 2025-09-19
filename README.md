# Flask API Project

## Overview
This project is a simple Flask API that serves as a starting point for building RESTful web services. It includes basic structure and files necessary for a Flask application.

## Project Structure
```
flask-api-project
├── app
│   ├── __init__.py
│   ├── routes.py
│   └── models.py
├── tests
│   └── test_routes.py
├── requirements.txt
├── config.py
└── README.md
```

## Setup Instructions

1. **Clone the repository**
   ```
   git clone <repository-url>
   cd flask-api-project
   ```

2. **Create a virtual environment**
   ```
   python -m venv venv
   ```

3. **Activate the virtual environment**
   - On Windows:
     ```
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```
   pip install -r requirements.txt
   ```

## Usage

To run the Flask application, set the `FLASK_APP` environment variable and start the server:

```
export FLASK_APP=app
flask run
```

Visit `http://127.0.0.1:5000` in your browser to access the API.

## Running Tests

To run the tests, ensure your virtual environment is activated and execute:

```
pytest tests/test_routes.py
```

## Contributing

Feel free to submit issues or pull requests for improvements or bug fixes. 

## License

This project is licensed under the MIT License.