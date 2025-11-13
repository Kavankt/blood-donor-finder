# 1. Use Python base image
FROM python:3.9

# 2. Set working directory inside container
WORKDIR /app

# 3. Copy project files
COPY . .

# 4. Install dependencies
RUN pip install -r requirements.txt

# 5. Expose container port
EXPOSE 5000

# 6. Run the application
CMD ["python", "app.py"]
