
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
