
variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "bluesky-realtime-platform"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "vpc_cidr" {
  description = "CIDR block for the project VPC"
  type        = string
  default     = "10.0.0.0/16"
}



variable "availability_zone_ids" {
  description = "Availability Zone IDs for the project"
  type        = list(string)
  default     = ["eun1-az1", "eun1-az2"]
}
