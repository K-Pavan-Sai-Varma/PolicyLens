"""Start the standard local API using the same persistent quota checks."""

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.api.main:create_app", factory=True, host="127.0.0.1", port=8000)
