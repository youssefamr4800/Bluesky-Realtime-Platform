# ECS Task Execution Role
# Used by ECS/Fargate to pull images and publish container logs.

data "aws_iam_policy_document" "ecs_tasks_assume_role" {
  statement {
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["ecs-tasks.amazonaws.com"]
    }

    actions = ["sts:AssumeRole"]
  }
}

resource "aws_iam_role" "ecs_execution" {
  name               = "${var.project_name}-${var.environment}-ecs-execution"
  assume_role_policy = data.aws_iam_policy_document.ecs_tasks_assume_role.json

  tags = {
    Name = "${var.project_name}-${var.environment}-ecs-execution"
    Tier = "application"
  }
}

resource "aws_iam_role_policy_attachment" "ecs_execution" {
  role = aws_iam_role.ecs_execution.name

  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}


# ECS Task Role
# Used by the Python application running inside the container.

resource "aws_iam_role" "ecs_task" {
  name               = "${var.project_name}-${var.environment}-ecs-task"
  assume_role_policy = data.aws_iam_policy_document.ecs_tasks_assume_role.json

  tags = {
    Name = "${var.project_name}-${var.environment}-ecs-task"
    Tier = "application"
  }
}


# MSK IAM permissions for the ingestion producer.
# The producer can publish to the project's Kafka topics.
# It cannot create or delete topics.


data "aws_iam_policy_document" "msk_producer" {
  statement {
    sid    = "ConnectAndWriteIdempotently"
    effect = "Allow"

    actions = [
      "kafka-cluster:Connect",
      "kafka-cluster:WriteDataIdempotently"
    ]

    resources = [
      aws_msk_cluster.main.arn
    ]
  }

  statement {
    sid    = "WriteToProjectTopics"
    effect = "Allow"

    actions = [
      "kafka-cluster:DescribeTopic",
      "kafka-cluster:WriteData"
    ]

    resources = [
      "${replace(aws_msk_cluster.main.arn, ":cluster/", ":topic/")}/*"
    ]
  }
}


resource "aws_iam_role_policy" "msk_producer" {
  name   = "${var.project_name}-${var.environment}-msk-producer"
  role   = aws_iam_role.ecs_task.id
  policy = data.aws_iam_policy_document.msk_producer.json
}
