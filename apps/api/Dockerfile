FROM python:3.12-slim
WORKDIR /srv
COPY apps/api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY apps/api/main.py .
COPY apps/api/analysis.py apps/api/compare.html apps/api/
COPY apps/api/releases.py apps/api/releases.py
COPY apps/api/location.py apps/api/location.py
COPY packages/geo/walk.py packages/geo/walk.py
ENV PYTHONPATH=/srv
COPY packages/scoring/scoring.py packages/scoring/scoring.py
USER 10001
CMD ["uvicorn","main:app","--host","0.0.0.0","--no-access-log"]
