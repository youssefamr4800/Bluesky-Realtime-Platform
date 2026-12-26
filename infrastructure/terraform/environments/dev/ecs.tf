
# ECS Cluster
resource "aws_ecs_cluster" "main" {
  name = "${var.project_name}-${var.environment}-cluster"

  tags = {
    Name = "${var.project_name}-${var.environment}-cluster"
    Tier = "application"
  }
}

# CloudWatch Log Group
resource "aws_cloudwatch_log_group" "ingestion" {
  name              = "/ecs/${var.project_name}-${var.environment}/ingestion"
  retention_in_days = 7

  tags = {
    Name = "${var.project_name}-${var.environment}-ingestion-logs"
    Tier = "application"
  }
}



# ECS Fargate Task Definition
resource "aws_ecs_task_definition" "ingestion" {
  family                   = "${var.project_name}-${var.environment}-ingestion"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"

  cpu    = 256
  memory = 512

  execution_role_arn = aws_iam_role.ecs_execution.arn
  task_role_arn      = aws_iam_role.ecs_task.arn

  container_definitions = jsonencode([
    {
      name      = "ingestion"
      image     = "${aws_ecr_repository.ingestion.repository_url}:v0.1.0"
      essential = true

      environment = [
        {
          name  = "APP_ENV"
          value = "production"
        },
        {
          name  = "AWS_REGION"
          value = "eu-north-1"
        },
        {
          name  = "LOG_LEVEL"
          value = "INFO"
        },
        {
          name  = "KAFKA_BOOTSTRAP_SERVERS"
          value = aws_msk_cluster.main.bootstrap_brokers_sasl_iam
        },
        {
          name  = "JETSTREAM_URL"
          value = "wss://jetstream.us-east.bsky.network/xrpc/network.bsky.jetstream.subscribeEvents"
        }
      ]

      logConfiguration = {
        logDriver = "awslogs"

        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.ingestion.name
          "awslogs-region"        = "eu-north-1"
          "awslogs-stream-prefix" = "ingestion"
        }
      }
    }
  ])

  tags = {
    Name = "${var.project_name}-${var.environment}-ingestion"
    Tier = "application"
  }
}
