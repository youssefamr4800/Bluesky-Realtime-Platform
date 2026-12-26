
output "vpc_id" {
  description = "ID of the project VPC"
  value       = aws_vpc.main.id
}

output "vpc_cidr" {
  description = "CIDR block of the project VPC"
  value       = aws_vpc.main.cidr_block
}

output "internet_gateway_id" {
  description = "ID of the project Internet Gateway"
  value       = aws_internet_gateway.main.id
}


output "public_subnet_ids" {
  description = "IDs of the public subnets"
  value = [
    aws_subnet.public_a.id,
    aws_subnet.public_b.id
  ]
}

output "public_route_table_id" {
  description = "ID of the public route table"
  value       = aws_route_table.public.id
}

output "private_subnet_ids" {
  description = "IDs of the private subnets"
  value = [
    aws_subnet.private_a.id,
    aws_subnet.private_b.id
  ]
}

output "private_route_table_id" {
  description = "ID of the private route table"
  value       = aws_route_table.private.id
}

output "ingestion_security_group_id" {
  description = "Security group ID for the ingestion service"
  value       = aws_security_group.ingestion.id
}

output "kafka_security_group_id" {
  description = "Security group ID for Amazon MSK"
  value       = aws_security_group.kafka.id
}

output "nat_gateway_id" {
  description = "ID of the NAT Gateway"
  value       = aws_nat_gateway.main.id
}

output "nat_gateway_public_ip" {
  description = "Elastic IP of the NAT Gateway"
  value       = aws_eip.nat.public_ip
}

output "ecr_repository_url" {
  description = "URL of the ingestion ECR repository"
  value       = aws_ecr_repository.ingestion.repository_url
}

output "ecr_repository_arn" {
  description = "ARN of the ingestion ECR repository"
  value       = aws_ecr_repository.ingestion.arn
}

output "msk_cluster_arn" {
  description = "ARN of the Amazon MSK cluster"
  value       = aws_msk_cluster.main.arn
}

output "msk_cluster_name" {
  description = "Name of the Amazon MSK cluster"
  value       = aws_msk_cluster.main.cluster_name
}

output "msk_bootstrap_brokers_sasl_iam" {
  description = "MSK bootstrap brokers using IAM authentication"
  value       = aws_msk_cluster.main.bootstrap_brokers_sasl_iam
}