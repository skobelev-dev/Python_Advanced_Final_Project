FROM python:3.13.3

WORKDIR /app

COPY pyproject.toml poetry.lock ./

RUN pip install poetry==2.2.1
RUN poetry config virtualenvs.create false
RUN poetry install --no-root --without dev

COPY . .

COPY src/ ./src/

ENV PYTHONPATH=/app/src

EXPOSE 80

CMD ["python", "-m", "src.main"]