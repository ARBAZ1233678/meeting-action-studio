FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --only-binary=:all: -r requirements.txt && useradd --uid 10001 --create-home studio
COPY server.py .
COPY app ./app
COPY static ./static
COPY examples ./examples
USER studio
ENV HOST=0.0.0.0 PORT=8000 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
EXPOSE 8000
CMD ["python","server.py"]
