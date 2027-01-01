FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt fastapi uvicorn websockets pydantic

COPY . .

EXPOSE 8080

CMD ["sh", "-c", "uvicorn api_server:app --host 0.0.0.0 --port 8000 & streamlit run clinic_bot.py --server.port=8080 --server.address=0.0.0.0"]

