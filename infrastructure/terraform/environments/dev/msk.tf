
# MSK Broker Configuration
resource "aws_msk_configuration" "main" {
  name           = "${var.project_name}-${var.environment}-kafka-config"
  description    = "Kafka configuration for the Bluesky real-time platform"
  kafka_versions = ["3.8.x"]

  server_properties = <<-PROPERTIES
    auto.create.topics.enable = false
    delete.topic.enable = true
    log.retention.hours = 24
  PROPERTIES
}

# Amazon MSK Provisioned Cluster
resource "aws_msk_cluster" "main" {
  cluster_name           = "${var.project_name}-${var.environment}-msk"
  kafka_version          = "3.8.x"
  number_of_broker_nodes = 2

  broker_node_group_info {
    instance_type = "kafka.t3.small"

    client_subnets = [
      aws_subnet.private_a.id,
      aws_subnet.private_b.id
    ]

    security_groups = [
      aws_security_group.kafka.id
    ]

    storage_info {
      ebs_storage_info {
        volume_size = 40
      }
    }
  }

  client_authentication {
    sasl {
      iam = true
    }
  }

  encryption_info {
    encryption_in_transit {
      client_broker = "TLS"
      in_cluster    = true
    }
  }

  configuration_info {
    arn      = aws_msk_configuration.main.arn
    revision = aws_msk_configuration.main.latest_revision
  }

  enhanced_monitoring = "DEFAULT"

  tags = {
    Name = "${var.project_name}-${var.environment}-msk"
    Tier = "data"
  }
}
