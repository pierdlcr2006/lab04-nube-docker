FROM python:3.12

WORKDIR /app

RUN apt-get update \
    && apt-get install -y ffmpeg ca-certificates \
    && apt-get clean

COPY . .
RUN pip install -r requirements.txt

EXPOSE 8080

ENV FLASK_APP=app.py \
    FLASK_RUN_HOST=0.0.0.0

CMD ["flask", "run", "--port=8080"]
