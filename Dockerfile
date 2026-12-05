FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends poppler-utils && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir reportlab==4.2.5 Pillow==11.3.0
WORKDIR /app
COPY MDPD_ACRP_SharePoint_SOP_Update.zip apply_mobile_release.py apply_railway_accounts.py apply_discipline.py test_discipline.py police_reports.py police_reports_ui.js apply_police_reports.py test_police_reports.py police_review.py police_review_ui.js apply_police_review.py test_police_review.py apply_mdpd_theme.py mdpd_theme.css radio_sop.json build_radio_sop.py apply_radio_sop.py radio_sop_ui.js fto.py fto_ui.js apply_fto.py build_training_sop.py training_source.json test_fto.py discord_auth.py discord_ui.js apply_discord.py test_discord.py mdpd_discord.py apply_discord_bridge.py ./
RUN python -m zipfile -e MDPD_ACRP_SharePoint_SOP_Update.zip . && python apply_mobile_release.py && python apply_railway_accounts.py && python apply_discipline.py && python apply_police_reports.py && python apply_police_review.py && python apply_mdpd_theme.py && python apply_radio_sop.py && python apply_fto.py && python apply_discord.py && python apply_discord_bridge.py && python -m py_compile mdpd_discord.py && python -m py_compile discord_auth.py && python test_discord.py && python -m py_compile fto.py && python test_fto.py && python -m py_compile app.py police_reports.py police_review.py && python test_discipline.py && python test_police_reports.py && python test_police_review.py
ENV MDPD_HOST=0.0.0.0 MDPD_SECURE_COOKIE=1 MDPD_DB=/data/mdpd.sqlite3
CMD ["python", "app.py"]
