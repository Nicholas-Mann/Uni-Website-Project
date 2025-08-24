# ///////////////////////////////////////////////////////////////////////////
# Dockerfile for containerized devops
# Build: docker build --tag <image-name>:latest .
# Run: docker run -p 9000:9000 <image-name>:latest
# ///////////////////////////////////////////////////////////////////////////

# base python image
FROM python:3.11.2-alpine3.17

# flask working directory
WORKDIR /

# copy requirements.txt and install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# copy the rest of the files
COPY . .

# expose port 9001
ARG PORT=9001
EXPOSE $PORT

# run the application
CMD ["python", "run.py"]
