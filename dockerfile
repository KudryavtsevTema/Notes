FROM python:3.11-slim

WORKDIR /app

# Ставим torch с официального индекса PyTorch
RUN pip install --no-cache-dir torch==2.7.1 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .

# Остальные зависимости (без torch)
RUN pip install --no-cache-dir -r requirements.txt --no-deps

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]