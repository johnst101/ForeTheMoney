FROM python:3.14-slim

WORKDIR /backend

COPY ./backend/requirements.txt /backend/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /backend/requirements.txt

COPY ./backend/app /backend/app
COPY ./frontend /frontend

CMD ["fastapi", "run", "app/main.py", "--port", "80"]