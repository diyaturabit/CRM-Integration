if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="192.168.1.70", port=8000, reload=True)
