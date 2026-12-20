FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
# First start: train the model if none exists. Demo data is loaded only when SEED_DEMO_DATA=1.
CMD ["sh", "-c", "[ -f ml/artifacts/model.joblib ] || python -m ml.train; [ \"$SEED_DEMO_DATA\" = 1 ] && python -m scripts.seed_db; uvicorn app.main:app --host 0.0.0.0 --port 8000"]
