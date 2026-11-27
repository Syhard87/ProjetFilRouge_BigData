# Image Flink officielle + connecteur Kafka pour Flink SQL
FROM flink:1.20.1-scala_2.12-java17
ARG CONNECTEUR=https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka/3.3.0-1.20/flink-sql-connector-kafka-3.3.0-1.20.jar
ADD ${CONNECTEUR} /opt/flink/lib/
RUN chmod 644 /opt/flink/lib/flink-sql-connector-kafka-*.jar
