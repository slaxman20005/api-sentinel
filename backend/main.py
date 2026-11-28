
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from pathlib import Path

app = FastAPI(
    title="API Sentinel",
    description="Intelligent API Security Assessment Platform",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent.parent

app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "frontend"),
    name="static"
)

# Fictional demonstration records
STUDENTS = {
    101: {
        "id": 101,
        "name": "Alice Example",
        "email": "alice@example.test",
        "owner": "alice"
    },
    102: {
        "id": 102,
        "name": "Bob Example",
        "email": "bob@example.test",
        "owner": "bob"
    }
}

# Demonstration-only authentication tokens
DEMO_TOKENS = {
    "alice-demo-token": "alice",
    "bob-demo-token": "bob"
}


@app.get("/")
def home():
    return {
        "project": "API Sentinel",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs",
        "dashboard": "/dashboard"
    }


@app.get("/api/health")
def health():
    return {"status": "healthy"}


# Intentionally vulnerable local demonstration endpoint
@app.get("/demo/students/{student_id}")
def vulnerable_student(student_id: int):
    student = STUDENTS.get(student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student


# Secure demonstration endpoint
@app.get("/secure/students/{student_id}")
def secure_student(
    student_id: int,
    authorization: str | None = Header(default=None)
):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    token = authorization.split(" ", 1)[1]
    username = DEMO_TOKENS.get(token)

    if not username:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    student = STUDENTS.get(student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if student["owner"] != username:
        raise HTTPException(
            status_code=403,
            detail="Access forbidden"
        )

    return {
        "id": student["id"],
        "name": student["name"],
        "email": student["email"]
    }


def run_security_assessment():
    findings = []
    results = []

    with TestClient(app) as client:

        # Test 1: Demonstration endpoint authentication
        response = client.get("/demo/students/101")
        passed = response.status_code == 200

        results.append({
            "test": "Demo endpoint accessibility",
            "status": "PASS" if passed else "FAIL",
            "http_status": response.status_code
        })

        if passed:
            findings.append({
                "title": "Missing Authentication",
                "category": "Authentication",
                "severity": "HIGH",
                "endpoint": "/demo/students/{student_id}",
                "evidence": "Unauthenticated request returned a record.",
                "recommendation": "Require authentication on protected endpoints."
            })

        # Test 2: Cross-user authorization
        response = client.get(
            "/secure/students/102",
            headers={
                "Authorization": "Bearer alice-demo-token"
            }
        )

        passed = response.status_code == 403

        results.append({
            "test": "Cross-user authorization",
            "status": "PASS" if passed else "FAIL",
            "http_status": response.status_code
        })

        if not passed:
            findings.append({
                "title": "Possible BOLA Vulnerability",
                "category": "Authorization",
                "severity": "HIGH",
                "endpoint": "/secure/students/{student_id}",
                "evidence": "Cross-user access was unexpectedly permitted.",
                "recommendation": "Enforce resource ownership checks."
            })

        # Test 3: Owner access
        response = client.get(
            "/secure/students/102",
            headers={
                "Authorization": "Bearer bob-demo-token"
            }
        )

        passed = response.status_code == 200

        results.append({
            "test": "Authorized owner access",
            "status": "PASS" if passed else "FAIL",
            "http_status": response.status_code
        })

        # Test 4: Missing token rejection
        response = client.get("/secure/students/101")
        passed = response.status_code == 401

        results.append({
            "test": "Missing-token rejection",
            "status": "PASS" if passed else "FAIL",
            "http_status": response.status_code
        })

    return {
        "project": "API Sentinel",
        "tests_run": len(results),
        "passed": sum(r["status"] == "PASS" for r in results),
        "failed": sum(r["status"] == "FAIL" for r in results),
        "findings": findings,
        "test_results": results
    }


@app.post("/api/scan")
def scan():
    return run_security_assessment()


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard():
    file = BASE_DIR / "frontend" / "index.html"

    if not file.exists():
        raise HTTPException(
            status_code=404,
            detail="Dashboard not created yet"
        )

    return file.read_text(encoding="utf-8")
