FROM python:3.13-alpine
WORKDIR /app
COPY app.py build_db.py ./
RUN python build_db.py && rm build_db.py
USER nobody
CMD ["python", "-u", "app.py"]
