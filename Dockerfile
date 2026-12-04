FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/*
WORKDIR /app
RUN pip install --no-cache-dir 'PyMuPDF>=1.26.5,<1.27'
COPY MDPD_ACRP_SharePoint_SOP_Update.zip apply_mobile_release.py apply_railway_accounts.py ./
RUN python -m zipfile -e MDPD_ACRP_SharePoint_SOP_Update.zip . && python apply_mobile_release.py && python apply_railway_accounts.py && python -m py_compile app.py
ENV MDPD_HOST=0.0.0.0 MDPD_SECURE_COOKIE=1 MDPD_DB=/data/mdpd.sqlite3
CMD ["python", "app.py"]
