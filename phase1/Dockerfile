FROM neo4j:5.26-community

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends python3 python3-pip wget \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.txt

RUN mkdir -p /data/source \
    && wget -q -O /data/source/yellow_tripdata_2022-03.parquet \
       https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2022-03.parquet

COPY data_loader.py interface.py entrypoint.sh ./
RUN chmod +x entrypoint.sh

ENTRYPOINT ["/app/entrypoint.sh"]

