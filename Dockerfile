FROM python:3.11-slim
WORKDIR /opt/retailsync
RUN apt-get update && apt-get install -y default-jdk && rm -rf /var/lib/apt/lists/*
ENV JAVA_HOME=/usr/lib/jvm/default-java
COPY requirements.txt .
RUN pip install --no-cache-dir pandas numpy pyarrow pyspark sqlalchemy
COPY . .
RUN python generate_sample_data.py
CMD ["python", "run_all.py"]
