FROM python:3.14-slim

WORKDIR /app

ENV PYTHONPATH=/app:/app/genproto

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY server.py agent.py checkout.py tools.py state.py database.py ./
COPY genproto/ ./genproto/
COPY evaluation/ ./evaluation/
COPY monitoring/ ./monitoring/

EXPOSE 5050

CMD ["python", "server.py"]