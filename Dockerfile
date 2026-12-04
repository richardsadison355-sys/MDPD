FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY MDPD_ACRP_SharePoint_SOP_Update.zip apply_mobile_release.py apply_railway_accounts.py apply_discipline.py test_discipline.py police_reports.py police_reports_ui.js apply_police_reports.py test_police_reports.py police_review.py police_review_ui.js apply_police_review.py test_police_review.py apply_mdpd_theme.py mdpd_theme.css radio_sop.json build_radio_sop.py apply_radio_sop.py radio_sop_ui.js ./
RUN python -m zipfile -e MDPD_ACRP_SharePoint_SOP_Update.zip . && python apply_mobile_release.py && python apply_railway_accounts.py && python apply_discipline.py && python apply_police_reports.py && python apply_police_review.py && python apply_mdpd_theme.py && python apply_radio_sop.py && python -m py_compile app.py police_reports.py police_review.py && python test_discipline.py && python test_police_reports.py && python test_police_review.py
ENV MDPD_HOST=0.0.0.0 MDPD_SECURE_COOKIE=1 MDPD_DB=/data/mdpd.sqlite3
CMD ["python", "app.py"]
