# A container = the code + the exact libraries + the trained model, in one box.
# Build:  python train.py
#         docker build -t penguin-api .
# Run:    docker run -p 8080:8080 -e API_TOKEN=pick-a-long-random-string penguin-api
# Open:   http://127.0.0.1:8080/docs

# Start from a small official Python image
FROM python:3.11-slim

# Lets the same box run on AWS Lambda. On a laptop it does nothing.
COPY --from=public.ecr.aws/awsguru/aws-lambda-adapter:1.1.0 /lambda-adapter /opt/extensions/lambda-adapter

# Tell the Lambda adapter which port uvicorn uses, and where "am I alive?" is
ENV AWS_LWA_PORT=8080
ENV AWS_LWA_READINESS_CHECK_PATH=/health

# Work inside /app in the container
WORKDIR /app

# Install the exact library versions first (cached between builds)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy in the code and the saved model
COPY app.py model.joblib ./

# Do not run as the all-powerful root user
RUN useradd --create-home appuser
USER appuser

# Start the API when the container starts
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
