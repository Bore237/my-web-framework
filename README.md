# AsyncPy Framework 🚀

**AsyncPy** is a lightweight asynchronous web framework built from scratch using only Python's standard library.

Inspired by frameworks like Flask and FastAPI, this project aims to provide a simple yet powerful architecture for building asynchronous web applications with asyncio, without relying on external dependencies.

The framework implements its own HTTP/1.1 server, dynamic routing system, middleware architecture, request/response handling, error management, and advanced logging.

## ✨ Features
* Asynchronous HTTP Server – TCP server powered by asyncio, supporting multiple simultaneous connections.
* HTTP/1.1 Parsing – Handles HTTP methods, headers, query parameters, and request bodies.
* Dynamic Routing – Decorator-based routing with URL parameters and regular expression support.
* Request & Response Objects – Structured request handling, JSON parsing, and customizable HTTP responses.
* Middleware System – Extensible middleware architecture with before-request and after-request execution.
* Advanced Logging – Configurable logging with file rotation, request tracking, and error monitoring.
* Error Handling – Standardized JSON error responses and customizable exception handlers.
* JSON Support – Built-in JSON serialization and deserialization.
Streaming Responses – Support for asynchronous generators.
* Unit Testing – Automated tests for routing, HTTP parsing, middleware, and request/response handling.

## 🛠️ Technologies
* Python 3.11+
* asyncio – Asynchronous networking and concurrency.
* socket – TCP communication.
* re – URL pattern matching.
* json – JSON serialization and deserialization.
* logging – Application logging and monitoring.
* unittest – Unit testing.

No external dependencies required.

## 📁 Project Structure
``` text 
asyncpy-framework/
│
├── webframework/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   ├── request.py
│   │   ├── response.py
│   │   └── router.py
│   │
│   ├── middleware/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── logging.py
│   │   ├── cors.py
│   │   └── auth.py
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── parser.py
│   │   └── logger.py
│   │
│   └── tests/
│       ├── __init__.py
│       ├── test_server.py
│       ├── test_router.py
│       ├── test_middleware.py
│       └── test_request_response.py
│
├── app.py
├── main.py
├── README.md
└── .gitignore
```

## 🚀 Getting Started
#### Prerequisites
* Python 3.11 or higher.
* Git.

#### Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/asyncpy-framework.git

cd asyncpy-framework
```

No additional package installation is required.

### Run the application
```bash
python main.py
```

The development server will start on:

```text
http://127.0.0.1:8000
```

## 💡 Usage Example

Here's an example of how to create a simple web application using AsyncPy:

```python
from webframework import Application, Response

app = Application()


@app.route("/", methods=["GET"])
async def home(request):
    return Response.json({
        "message": "Welcome to AsyncPy!",
        "status": "running"
    })


@app.route("/users/{id}", methods=["GET"])
async def get_user(request):
    user_id = request.path_params["id"]

    return Response.json({
        "user_id": user_id
    })


@app.route("/users", methods=["POST"])
async def create_user(request):
    data = await request.json()

    return Response.json({
        "message": "User created successfully",
        "user": data
    }, status=201)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
```

Note: The example illustrates the intended API. It should be adapted to the actual implementation.

## ⚙️ Middleware Example

AsyncPy provides an extensible middleware system to process requests and responses.

Example of a logging middleware:

```python
@app.middleware
async def request_logger(request, call_next):
    print(f"{request.method} {request.path}")

    response = await call_next(request)

    print(f"Status: {response.status}")

    return response
```

Middleware can be used for:

* Request and response logging.
* Execution time measurement.
* CORS configuration.
* Authentication and authorization.

## 🧪 Testing

Run the unit tests using Python's built-in testing framework:

```bash
python -m unittest discover -s webframework/tests -v
```

Tests cover:

* HTTP request parsing.
* Static and dynamic routing.
* Middleware execution order.
* JSON request and response handling.
* Streaming responses.
* Error handling.

## 📊 Project Objectives

This project was developed as an advanced Python engineering exercise to explore:

* Asynchronous programming with asyncio.
* TCP socket communication.
* HTTP/1.1 protocol implementation.
* Software architecture and modular design.
* Decorators and dynamic function registration.
* Middleware patterns.
* Exception handling and logging.
* Unit testing and code maintainability.

## 🔮 Future Improvements

Potential improvements include:

* HTTP keep-alive and connection management.
* WebSocket support.
* Dependency injection.
* Request validation.
* Static file serving.
* HTTPS support.
* Performance benchmarking.
* More comprehensive HTTP protocol compliance.

## 📌 Project Information
| Property | Description |
| --- | --- |
| Project | AsyncPy Framework |
| Language | Python |
| Python Version | 3.11+ |
| Architecture | Asynchronous |
| Dependencies | Python Standard Library |
| Protocol | HTTP/1.1 |
| Estimated Development Time | 8 hours |
| Status | Educational Project |

## 📄 License

This project is available under the MIT License.
-- 
**Built with Python** 🐍 | **Powered by asyncio** ⚡