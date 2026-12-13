FROM python:3.12-slim
WORKDIR /app
COPY quantsoc ./quantsoc
RUN useradd --system --create-home lab && mkdir /data && chown lab /data
USER lab
ENV QUANTSOC_HOST=0.0.0.0 QUANTSOC_DB=/data/quantsoc.db PYTHONUNBUFFERED=1
EXPOSE 8765
CMD ["python","-m","quantsoc.server"]
