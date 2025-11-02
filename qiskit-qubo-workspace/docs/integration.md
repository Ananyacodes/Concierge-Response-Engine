## Integration snippets

### Trino connector (example for MinIO)

Place a catalog file in Trino's catalog directory (e.g. `minio.properties`):

```
connector.name=hive
hive.metastore.uri=thrift://<metastore-host>:9083
hive.s3.endpoint=http://minio:9000
hive.s3.aws-access-key=MINIO_ACCESS_KEY
hive.s3.aws-secret-key=MINIO_SECRET_KEY
```

### Splunk HEC -> Ingest

Forward events to the SoC via `/v1/analyze` or into Kafka topic `qinsight.events`.
