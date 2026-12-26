
resource "aws_vpc" "main" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "${var.project_name}-${var.environment}-vpc"
  }
}

# Internet Gateway
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${var.environment}-igw"
  }
}



# Elastic IP for NAT Gateway
resource "aws_eip" "nat" {
  domain = "vpc"

  tags = {
    Name = "${var.project_name}-${var.environment}-nat-eip"
  }
}

# NAT Gateway in Public Subnet A
resource "aws_nat_gateway" "main" {
  allocation_id = aws_eip.nat.id
  subnet_id     = aws_subnet.public_a.id

  tags = {
    Name = "${var.project_name}-${var.environment}-nat-gateway"
  }

  depends_on = [
    aws_internet_gateway.main
  ]
}

# Private Route Table: Internet access through NAT Gateway
resource "aws_route" "private_nat" {
  route_table_id         = aws_route_table.private.id
  destination_cidr_block = "0.0.0.0/0"
  nat_gateway_id         = aws_nat_gateway.main.id
}


# Public Subnets
resource "aws_subnet" "public_a" {
  vpc_id               = aws_vpc.main.id
  availability_zone_id = var.availability_zone_ids[0]
  cidr_block           = "10.0.1.0/24"

  map_public_ip_on_launch = true

  tags = {
    Name = "${var.project_name}-${var.environment}-public-a"
    Tier = "public"
  }
}

resource "aws_subnet" "public_b" {
  vpc_id               = aws_vpc.main.id
  availability_zone_id = var.availability_zone_ids[1]
  cidr_block           = "10.0.2.0/24"

  map_public_ip_on_launch = true

  tags = {
    Name = "${var.project_name}-${var.environment}-public-b"
    Tier = "public"
  }
}

# Public Route Table
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${var.environment}-public-rt"
    Tier = "public"
  }
}

resource "aws_route" "public_internet" {
  route_table_id         = aws_route_table.public.id
  destination_cidr_block = "0.0.0.0/0"
  gateway_id             = aws_internet_gateway.main.id
}

resource "aws_route_table_association" "public_a" {
  subnet_id      = aws_subnet.public_a.id
  route_table_id = aws_route_table.public.id
}

resource "aws_route_table_association" "public_b" {
  subnet_id      = aws_subnet.public_b.id
  route_table_id = aws_route_table.public.id
}

# Private Subnets
resource "aws_subnet" "private_a" {
  vpc_id               = aws_vpc.main.id
  availability_zone_id = var.availability_zone_ids[0]
  cidr_block           = "10.0.11.0/24"

  map_public_ip_on_launch = false

  tags = {
    Name = "${var.project_name}-${var.environment}-private-a"
    Tier = "private"
  }
}

resource "aws_subnet" "private_b" {
  vpc_id               = aws_vpc.main.id
  availability_zone_id = var.availability_zone_ids[1]
  cidr_block           = "10.0.12.0/24"

  map_public_ip_on_launch = false

  tags = {
    Name = "${var.project_name}-${var.environment}-private-b"
    Tier = "private"
  }
}

# Private Route Table
resource "aws_route_table" "private" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${var.environment}-private-rt"
    Tier = "private"
  }
}

resource "aws_route_table_association" "private_a" {
  subnet_id      = aws_subnet.private_a.id
  route_table_id = aws_route_table.private.id
}

resource "aws_route_table_association" "private_b" {
  subnet_id      = aws_subnet.private_b.id
  route_table_id = aws_route_table.private.id
}

# Security Groups

# ECS Ingestion Security Group
resource "aws_security_group" "ingestion" {
  name        = "${var.project_name}-${var.environment}-ingestion-sg"
  description = "Security group for the ECS ingestion service"
  vpc_id      = aws_vpc.main.id

  # Allow HTTPS outbound to Bluesky Jetstream
  egress {
    description = "Allow HTTPS outbound traffic"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  # Allow Kafka IAM TLS connections
  egress {
    description     = "Allow Kafka IAM TLS connections"
    from_port       = 9098
    to_port         = 9098
    protocol        = "tcp"
    security_groups = [aws_security_group.kafka.id]
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-ingestion-sg"
    Tier = "private"
  }
}

# Amazon MSK Security Group
resource "aws_security_group" "kafka" {
  name        = "${var.project_name}-${var.environment}-kafka-sg"
  description = "Security group for Amazon MSK brokers"
  vpc_id      = aws_vpc.main.id

  tags = {
    Name = "${var.project_name}-${var.environment}-kafka-sg"
    Tier = "private"
  }
}

# Kafka: Allow connections from ingestion
resource "aws_vpc_security_group_ingress_rule" "kafka_from_ingestion" {
  security_group_id            = aws_security_group.kafka.id
  referenced_security_group_id = aws_security_group.ingestion.id

  description = "Allow ingestion service to connect using IAM authentication"
  ip_protocol = "tcp"
  from_port   = 9098
  to_port     = 9098
}


# Amazon ECR Repository
resource "aws_ecr_repository" "ingestion" {
  name                 = "${var.project_name}-${var.environment}-ingestion"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = true

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "AES256"
  }

  tags = {
    Name = "${var.project_name}-${var.environment}-ingestion-ecr"
    Tier = "application"
  }
}

# ECR Lifecycle Policy
resource "aws_ecr_lifecycle_policy" "ingestion" {
  repository = aws_ecr_repository.ingestion.name

  policy = jsonencode({
    rules = [
      {
        rulePriority = 1
        description  = "Keep only the latest 10 tagged images"
        selection = {
          tagStatus      = "tagged"
          tagPatternList = ["*"]
          countType      = "imageCountMoreThan"
          countNumber    = 10
        }
        action = {
          type = "expire"
        }
      },
      {
        rulePriority = 2
        description  = "Expire untagged images after 14 days"
        selection = {
          tagStatus   = "untagged"
          countType   = "sinceImagePushed"
          countUnit   = "days"
          countNumber = 14
        }
        action = {
          type = "expire"
        }
      }
    ]
  })
}

resource "aws_vpc_security_group_ingress_rule" "kafka_internal" {
  security_group_id            = aws_security_group.kafka.id
  referenced_security_group_id = aws_security_group.kafka.id

  ip_protocol = "-1"
  description = "Allow internal broker communication"
}

resource "aws_vpc_security_group_egress_rule" "kafka_internal" {
  security_group_id            = aws_security_group.kafka.id
  referenced_security_group_id = aws_security_group.kafka.id

  ip_protocol = "-1"
  description = "Allow outbound internal broker communication"
}
